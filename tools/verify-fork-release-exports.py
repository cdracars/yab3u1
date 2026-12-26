"""Check actual release-browser exports independently, then slice with installed engines.

python tools/verify-fork-release-exports.py cube.3mf cube-downloads parrot.3mf parrot-downloads new-output bambu.exe snapmaker.exe
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import zipfile
from PIL import Image

HERE = Path(__file__).parent
geometry = runpy.run_path(str(HERE / 'verify-volume-colours.py'))['compare']
gradients = runpy.run_path(str(HERE / 'verify-native-gradient-archives.py'))['verify']
features = runpy.run_path(str(HERE / 'verify-slice-features.py'))['summarize']
digest = lambda file: sha256(Path(file).read_bytes()).hexdigest()


def main():
    cube, cube_dir, parrot, parrot_dir, new_out, bambu, snapmaker = sys.argv[1:]
    out = Path(new_out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    jobs, checks = [], []
    for kind, source, directory in [('cube', cube, cube_dir), ('parrot', parrot, parrot_dir)]:
        source = Path(source).resolve()
        bundles = sorted(Path(directory).glob('*.zip'))
        assert bundles, 'No browser downloads'
        for index, bundle in enumerate(bundles):
            with zipfile.ZipFile(bundle) as archive:
                report = archive.read('export-report.txt').decode()
                if kind == 'parrot':
                    assert report.count('SKIPPED ') == 2 and 'Native Gradients fork' in report
                for member in (name for name in archive.namelist() if name.endswith('.3mf')):
                    assert Path(member).name == member
                    project = out / f'{kind}-{index}-{len(jobs)}.3mf'
                    project.write_bytes(archive.read(member))
                    check = geometry(source, project, allow_xy_translation=True) if kind == 'cube' else gradients(source, project)
                    with zipfile.ZipFile(project) as native:
                        cfg = json.loads(native.read('Metadata/project_settings.config'))
                        pngs = [name for name in native.namelist() if name.startswith('Metadata/plate_') and name.endswith('.png')]
                        assert pngs
                        for name in pngs:
                            with Image.open(io.BytesIO(native.read(name))) as image:
                                image.load()
                                assert len(set(image.convert('RGBA').get_flattened_data())) > 1
                    target = 'bambu' if str(cfg['printer_settings_id']).startswith('Bambu') else 'snapmaker'
                    checks.append({'source_sha256': digest(source), 'project_sha256': digest(project),
                                   'kind': kind, 'target': target, 'thumbnail_count': len(pngs), **check})
                    jobs.append((project, target, 1 if kind == 'cube' else 4))

    def slice_one(job):
        project, target, expected_tools = job
        engine = Path(bambu if target == 'bambu' else snapmaker).resolve()
        folder = out / project.stem
        folder.mkdir()
        with (folder / 'slice.log').open('w', encoding='utf-8') as log:
            result = subprocess.run([str(engine), '--slice', '1', '--outputdir', str(folder), str(project)],
                                    stdout=log, stderr=subprocess.STDOUT, timeout=240)
        gcode = folder / 'plate_1.gcode'
        assert result.returncode == 0 and gcode.is_file(), f'Slice failed: {folder}'
        amounts = features(gcode)
        tools = {key.split('|T')[-1] for key in amounts}
        assert len(tools) == expected_tools
        return {'project': project.name, 'target': target, 'exit_code': result.returncode,
                'engine_sha256': digest(engine), 'gcode_sha256': digest(gcode), 'model_tools': sorted(tools)}

    with ThreadPoolExecutor(max_workers=2) as pool:
        slices = list(pool.map(slice_one, jobs))
    result = {'archives': checks, 'slices': slices}
    (out / 'verification.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f'{len(checks)} independent archive/thumbnail checks; {len(slices)} actual native slices PASS')


if __name__ == '__main__':
    main()
