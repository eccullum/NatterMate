# Building the Nattermate app (iPhone, iPad and Android)

The website keeps working exactly as before. These steps wrap the same app in a real app with
[Capacitor](https://capacitorjs.com), which adds:

- **Speech that works with the silent switch on** (iPhone and iPad), using the phone's own voices.
- **Automatic backups**: after changes (at most every 10 minutes) a copy is saved inside the app, keeping the last 7 days.
  On iPhone they are in the Files app under *On My iPhone > Nattermate > Nattermate > Automatic*, and the phone's
  iCloud backup keeps a copy off the device. On Android the phone's Google backup does the same.
- **A safety copy of the board in native storage**, so it comes back if the web view ever clears its storage.
- **Send backup** uses the phone's share sheet, and **Download backup file** saves into Files.

## One-off setup on Windows

1. Install **Node.js LTS** from nodejs.org.
2. Install **Android Studio** from developer.android.com (only needed for Android).
3. In PowerShell, in the NatterMate folder:

```
git pull
npm install
npm run build
npx cap add android
npx cap add ios
npm run patch-native
```

`npx cap add ios` works on Windows; it creates the iPhone project, which is then built in the cloud (see below).
Commit the new `android` and `ios` folders afterwards.

If `npm install` complains about "peer dependencies", run `npm install --legacy-peer-deps` instead.

## Every time the app changes

```
npm run sync
```

This copies the latest app into both native projects and re-applies the native settings.

## Android: test on a phone

1. On the Android phone: Settings > About phone > tap *Build number* 7 times, then turn on *USB debugging*
   in Developer options.
2. Plug the phone in, then run `npm run android`. Android Studio opens; press the green Run button.

## iPhone and iPad (no Mac needed)

Built in the cloud with Codemagic once the Apple Developer Program membership is set up. That is the next step;
a `codemagic.yaml` will be added then.

## Things to check on a real device

- Speech plays with the silent switch on (iPhone/iPad).
- Recording a family voice still works (the microphone permission prompt appears the first time).
- Taking or choosing a photo works.
- Settings > Backup > Send backup opens the share sheet.

## App ID

The app ID is `uk.co.nattermate.app` (in `capacitor.config.json`). It can be changed now, but **not after the
first upload to the App Store or Google Play**.

## Icons and splash screens

All icons (website, Android, iOS) and the loading screens are made from one drawing by `scripts/make_icons.py` (needs `rsvg-convert` and Pillow). The results are committed, so there is nothing to run on Windows. If the Android or iOS folder is ever re-created with `npx cap add`, ask for the icons to be regenerated.
