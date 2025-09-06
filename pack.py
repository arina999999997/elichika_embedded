import glob
import sys
import zipfile

def read_master_version(path):
    with open(path, "rb") as f:
        data = f.read()
        assert len(data) >= 21, "file is too short"
        length = int(data[20])
        version = str(data[21 : 21+length], 'utf-8')
        return version

def find_elichika_files(elichika_path):
    files = []
    files += glob.glob(f"{elichika_path}/assets/stages/**")
    files += glob.glob(f"{elichika_path}/assets/db/**/**")
    files += glob.glob(f"{elichika_path}/webui/*.ico")
    files += glob.glob(f"{elichika_path}/webui/**/*.html")
    # TODO: read static version from database
    master_version_gl = read_master_version(f"{elichika_path}/assets/db/gl/masterdata_a_en")
    master_version_jp = read_master_version(f"{elichika_path}/assets/db/jp/masterdata_a_ja")
    files += glob.glob(f"{elichika_path}/static/{master_version_gl}/**")
    files += glob.glob(f"{elichika_path}/static/{master_version_jp}/**")
    files += glob.glob(f"{elichika_path}/serverdata.db")
    files += glob.glob(f"{elichika_path}/privatekey.pem")
    return set(files), master_version_gl + master_version_jp
    
def generate_asset_package(elichika_path, output_path):
    files, version = find_elichika_files(elichika_path)
    # generate a version file so we can quickly check if we have extracted the data or not
    # this version file is read by libElichikaExtract as an assets file, but it's also included in the archive itself
    with open("version.txt", "w") as f:
        f.write(version)
    with zipfile.ZipFile(output_path, "w") as zf:
        for file in files:
            zf.write(filename=file, arcname=f"elichika/{file[len(elichika_path):]}")
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} path/to/elichika/dir")
    else:
        generate_asset_package(sys.argv[1], "elichika.zip")