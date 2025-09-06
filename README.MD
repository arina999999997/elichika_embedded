# Embedded elichika
This is the repository to embed elichika into the client itself.

## Comparision with regular elichika

| What     | Embeded elichika | Regular elichika |
|----------|------------------|----------------------------------|
|Installing| The server is installed along with the client| The server is installed separately on the same device with termux (or hosted externally on other devices)|
|Running   | Running the client also run the server, we need to wait for the server to run every time | The server has to be run and stopped manually, but we can restart the client without restarting the server|
|Updating  | Installing a new apk ON TOP of an existing one will update to the new version | Update has to done manually (in termux or on the external host) |
|Storage   | Lower as we do not need termux app | Higher as termux is needed (unless using external host)|
|WebUI     | Fully supported | Fully supported|

*: The first time running after installing / updating Embeded elichika will be slower because it has to extract data, but after that it's the same speed.

## FAQ

- Q: Where can I download this?

  A: Check the release tab on github.

- Q: Why should I use this over regular elichika?
  
  A: This is easier to install and update, you just download the apk and install. Running is also simpler since you don't need to make sure the server is running.
  
- Q: Do I need the internet to play?

  A: You will need the internet to download assets if the game need some assets not saved on your device yet. By doing a full download, you can play fully offline. Do note that if you update to a new version, some more assets will be required as more contents become available.

- Q: Can I keep my progress if I delete the app?

  A: If you delete the app, you will also delete the server so the data is lost. If you want to still save that data, go to http://127.0.0.1:8080/webui/user and make a backup (in json or .db). Once you reinstall, you can make an account, go to the same address and restore your progress.

- Q: Can I move my progress to a new device?

  A: You will need to use the same backup method mentioned above.

## Technical details

### Embedding and running the server
`elichika` is first compiled into a shared object:

- The `elichika` codebase have build options comments to make this easier.
- Checkout the `elichika/bin/build_embedded.sh` to see how it works:
  - Note that crossbuild is not supported, and it's best to just build on the targeted os and architecture.

When the shared object is ran, the server will start. This can be achieved by adding this library to the app and run it:

- Pack `libElichika.so` into the apk in `<extracted apk dir>/lib/<arch>` (assuming apktool is used).
- Load `libElichika.so` from the app. This can be done with:
  - Either modify the java side (smali patching) to call `System.loadLibrary("elichika")` directly.
  - Or link it into some other `.so` to be loaded when that lib is loaded.
  - Or some other method.
  - Here we use smali patching as that allow for control over when exactly the server is run.

### Packing assets for the server
As `elichika` needs certain assets to run, those need to be packed into the apk too:

- To remove dependency on `git`, the shared object `elichika` cannot setup from the assets submodule. Therefore, it need the assets to be ready made.
- To do that, run `elichika` on a normal installation first, then use `pack.py` to package the assets into a single `elichika` archive file.
- This archive is packed into the `.apk` and will be extracted upon installation / updates:
  - To pack assets, just copy the `elichika` archive into `<extracted apk dir>/assets` (assuming apktool is used).

However, it's not as simple as just accessing the files. We need to unpack the files into a place where `elichika` can find them:

- This is where `libUnpackElichika` comes in.
- This implement the unpacking features and put the files where `elichika` expect them.
- The library is implemented in C++ and implement a function that will be called from java, so we need to do some smali patching to get it to work.
- Technically this can be done fully in smali, but it would be much more complicated than this setup.

As an aside, we could modify `elichika` to download the assets over the internet, but that just add more dependency on external server.

### Smali patching
All the patching necessary can be done in `smali/com/unity3d/player/UnityPlayer.smali`:

- The static constructor is patched to also load `libUnpackElichika.so` along with `libmain.so`.
- The constructor is patched to call `unpackAndStartElichika`.
- New method `unpackAndStartElichika` is implemented:
  - Get the assets, then call the `unpackElichika` method which we implemented in `libUnpackElichika.so`.
  - After unpacking the assets, load `libElichika.so` to start the server.

### Technical FAQ
Some explainations for people seeking to learn more technical things.

Why are `elichika` assets packed into an archive?

- At first, I packed the files individually, but that make it takes forever to extract.
- This is most likely because we are calling between C++ and Java a lot.
- Packing into an archive doesn't reduce the size (as the apk already compress it), but it minimise calling between C++ and Java, leading to faster speed.

Why not take this idea all the way and have an install that also have all the assets file in it?

- This is not doable as is because the APK format have a size limit.
- It can probably still be done:
  - Split the cdn files into multiple apks.
  - Each will install on top of the previous one, extracting new files will keeping the existing one intact.
  - Maybe I'll do this at a later date.

Can this idea be used to make a server app that just run the server on android, without the needs for termux?

- Yes. You will have to modify the path that `elichika` use, but in principle, you can make a simple app that load `libElichika.so` on command and it can start the server that way.

## Special thanks 

Special thanks to AuahDark and ethanthesleepyone for helpful discussions and ideas.

Special thanks for caret for hosting the discord server where those discussions could take place.