# script to build embedded client
# Replace the hardcoded paths with your paths if you want to use this
ELICHIKA_NORMAL_ROOT = "D:/sifas/elichika"
# Where can libElichika.so be located on the targeted system after it has been build
# For the author, this was done on termux and then the file was copied into a place that adb pull can reach
# Note that we need both version for gl and jp
LIBELICHIKASO_PATH_GL = "/storage/emulated/0/Download/libElichika_GL.so"
LIBELICHIKASO_PATH_JP = "/storage/emulated/0/Download/libElichika_JP.so"

ELICHIKA_CLIENT_PROJECT_GL = "D:/sifas/clients/apk/LLAS_GL"
ELICHIKA_CLIENT_PROJECT_JP = "D:/sifas/clients/apk/LLAS_JP"

import pack
import shutil
import os

def copy_overwrite(from_path, to_path):
    if os.path.exists(to_path):
        os.remove(to_path)
    shutil.copy(from_path, to_path)
def move_overwrite(from_path, to_path):
    if os.path.exists(to_path):
        os.remove(to_path)
    shutil.move(from_path, to_path)


print("Packing assets")
pack.generate_asset_package(
    ELICHIKA_NORMAL_ROOT, "elichika.zip"
)  # generate the package into elichika.zip and version.txt
# pull libElichika.so from a connected android device that was used to build it
print("Setting up build project")
assert os.system(f"adb pull {LIBELICHIKASO_PATH_GL}") == 0, "failed to pull libElichika_GL.so"
assert os.system(f"adb pull {LIBELICHIKASO_PATH_JP}") == 0, "failed to pull libElichika_JP.so"
# then inject libElichika.so, libUnpackElichika.so, UnityPlayer.smali, and the assets into the ELICHIKA_CLIENT_PROJECT_VERSION:
# - ELICHIKA_CLIENT_PROJECT_VERSION is an extraction done with apktool and can be rebuilt with it
# - This script that we are free to modify the files in this project, so beware of losing work
# - It is recommended to use git for these directories, so we can revert any change made by this tool
# note that libElichika.so and libUnpackElichika.so can't be shared between version due to some path different
# but UnityPlayer.smali can be shared
move_overwrite("libElichika_GL.so", f"{ELICHIKA_CLIENT_PROJECT_GL}/lib/arm64-v8a/libElichika.so")
copy_overwrite("libUnpackElichika/libUnpackElichika_GL.so", f"{ELICHIKA_CLIENT_PROJECT_GL}/lib/arm64-v8a/libUnpackElichika.so")
copy_overwrite("smali/embedded/UnityPlayer.smali", f"{ELICHIKA_CLIENT_PROJECT_GL}/smali/com/unity3d/player/UnityPlayer.smali")
copy_overwrite("elichika.zip", f"{ELICHIKA_CLIENT_PROJECT_GL}/assets/elichika.zip")
copy_overwrite("version.txt", f"{ELICHIKA_CLIENT_PROJECT_GL}/assets/version.txt")

move_overwrite("libElichika_JP.so", f"{ELICHIKA_CLIENT_PROJECT_JP}/lib/arm64-v8a/libElichika.so")
copy_overwrite("libUnpackElichika/libUnpackElichika_JP.so", f"{ELICHIKA_CLIENT_PROJECT_JP}/lib/arm64-v8a/libUnpackElichika.so")
copy_overwrite("smali/embedded/UnityPlayer.smali", f"{ELICHIKA_CLIENT_PROJECT_JP}/smali/com/unity3d/player/UnityPlayer.smali")
copy_overwrite("elichika.zip", f"{ELICHIKA_CLIENT_PROJECT_JP}/assets/elichika.zip")
copy_overwrite("version.txt", f"{ELICHIKA_CLIENT_PROJECT_JP}/assets/version.txt")

# then call a build script which just use apk tool and sign it with uber-apk-signer or apk-signer
# you will need to prepare this build file yourself
print("Building")
assert(os.system(f"cd {ELICHIKA_CLIENT_PROJECT_JP} && build") == 0)
assert(os.system(f"cd {ELICHIKA_CLIENT_PROJECT_GL} && build") == 0)

print("Pulling files")
# finally pulling the app back to this dir
copy_overwrite(f"{ELICHIKA_CLIENT_PROJECT_JP}/dist/LLAS_JP-aligned-debugSigned.apk", "LLAS_JP_embedded.apk")
copy_overwrite(f"{ELICHIKA_CLIENT_PROJECT_GL}/dist/LLAS_GL-aligned-debugSigned.apk", "LLAS_GL_embedded.apk")