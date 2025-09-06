#include <android/asset_manager_jni.h>
#include <android/log.h>
#include <jni.h>

#include <fstream>
#include <string>

#ifdef GLOBAL_VERSION
const std::string SIFAS_ROOT = "/storage/emulated/0/Android/data/com.klab.lovelive.allstars.global/";
#else 
const std::string SIFAS_ROOT = "/storage/emulated/0/Android/data/com.klab.lovelive.allstars/";
#endif

const std::string ELICHIKA_ROOT = SIFAS_ROOT + "elichika/";

extern "C" JNIEXPORT jboolean JNICALL Java_com_unity3d_player_UnityPlayer_unpackElichika(JNIEnv* env, jclass upc,
                                                                                     jobject java_asset_manager) {
    if (system(("ls " + SIFAS_ROOT).c_str())) {
        __android_log_print(ANDROID_LOG_INFO, "elichika", "sifas root doesn't exists, attempting to create it");
        if (system(("mkdir -p -m 2770 " + SIFAS_ROOT).c_str())) {
            __android_log_print(ANDROID_LOG_WARN, "elichika",
                                "sifas root doesn't exists and can't be created, skipping this run");
            return false;
        }
    }
    // read version string from disk
    std::string version_string = "";
    {
        std::ifstream version_file(SIFAS_ROOT + "version.txt");
        if (!version_file) {
            __android_log_print(ANDROID_LOG_INFO, "elichika", "no version file found");
        } else {
            version_file >> version_string;
            __android_log_print(ANDROID_LOG_INFO, "elichika", ("found existing version: " + version_string).c_str());
        }
    }
    AAssetManager* asset_manager = AAssetManager_fromJava(env, java_asset_manager);
    AAsset* version_asset = AAssetManager_open(asset_manager, "version.txt", AASSET_MODE_BUFFER);
    if (version_asset == nullptr) {
        __android_log_print(ANDROID_LOG_FATAL, "elichika",
                            "no version file found in assets, assuming this is not an embeded client!");
        throw;
    }
    const char* version_buffer = static_cast<const char*>(AAsset_getBuffer(version_asset));
    const size_t version_length = AAsset_getLength(version_asset);
    const std::string asset_version_string(version_buffer, version_length);
    AAsset_close(version_asset);
    if (asset_version_string == version_string) {
        __android_log_print(ANDROID_LOG_INFO, "elichika", "asset already unpacked, no need to unpack again!");
        return true;
    }
    __android_log_print(
            ANDROID_LOG_INFO, "elichika",
            ("new asset version detected, updating from " + version_string + " to " + asset_version_string).c_str());
    // remove the existing data
    if (version_string != "") {
        const std::string remove_dirs[] = {"assets", "static", "webui", "admin"};  // other files will be overwritten
        for (auto&& dir : remove_dirs) {
            int exit_code = system(("rm -r " + ELICHIKA_ROOT + dir).c_str());
            if (exit_code != 0)
                __android_log_print(ANDROID_LOG_WARN, "elichika", ("failed to remove old data: " + dir).c_str());
        }
    }
    // write the zip to sifas root
    AAsset* archive_asset = AAssetManager_open(asset_manager, "elichika.zip", AASSET_MODE_STREAMING);
    char buffer[1024];
    std::ofstream zip_file(SIFAS_ROOT + "elichika.zip", std::ios::out | std::ios::binary);
    while (true) {
        int read = AAsset_read(archive_asset, static_cast<void*>(buffer), 1024);
        if (read < 0) {
            __android_log_print(ANDROID_LOG_FATAL, "elichika", "failed to read elichika archive from apk");
            throw;
        }
        if (read == 0) break;  // eof
        zip_file.write(buffer, read);
        if (!zip_file) {
            __android_log_print(ANDROID_LOG_FATAL, "elichika", "failed to write elichika archive");
            throw;
        }
    }
    AAsset_close(archive_asset);
    zip_file.close();
    // then unzip it
    // TODO(zip): unzip might not be available
    int exit_code = system(("unzip -d " + SIFAS_ROOT + " -o " + SIFAS_ROOT + "elichika.zip").c_str());
    if (exit_code != 0) {
        __android_log_print(ANDROID_LOG_FATAL, "elichika", "failed extract elichika archive (unzip)");
        throw;
    }
    // after unzipping is done, write the version file
    std::ofstream version_file(SIFAS_ROOT + "version.txt", std::ios::out);
    version_file << asset_version_string;
    version_file.close();
    // and remove the archive
    exit_code = system(("rm " + SIFAS_ROOT + "elichika.zip").c_str());
    if (exit_code != 0) {
        __android_log_print(ANDROID_LOG_WARN, "elichika", "failed delete left over archive");
    }
    __android_log_print(ANDROID_LOG_INFO, "elichika", "unpacking done");
    return true;
}
