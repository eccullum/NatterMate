// Adds the settings the native projects need. Safe to run more than once.
// Run after `npx cap add ios` / `npx cap add android` and after each `npx cap sync`.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const done = [];
function patch(file, fn, label) {
  if (!existsSync(file)) { console.log(`- skipped ${label} (${file} not found; add that platform first)`); return; }
  const before = readFileSync(file, 'utf8'), after = fn(before);
  if (after !== before) { writeFileSync(file, after); done.push(label); } else console.log(`- ${label}: already done`);
}

// iOS: permission messages, show the app's Documents folder in the Files app
patch('ios/App/App/Info.plist', s => {
  const keys = {
    NSMicrophoneUsageDescription: 'Nattermate uses the microphone so family can record their own voice for a button.',
    NSCameraUsageDescription: 'Nattermate uses the camera to take photos for buttons.',
    NSPhotoLibraryUsageDescription: 'Nattermate uses your photos so you can add pictures of people and places to buttons.',
  };
  let add = '';
  for (const [k, v] of Object.entries(keys)) if (!s.includes(`<key>${k}</key>`)) add += `\t<key>${k}</key>\n\t<string>${v}</string>\n`;
  for (const k of ['UIFileSharingEnabled', 'LSSupportsOpeningDocumentsInPlace']) if (!s.includes(`<key>${k}</key>`)) add += `\t<key>${k}</key>\n\t<true/>\n`;
  return add ? s.replace(/<\/dict>\s*<\/plist>\s*$/, `${add}</dict>\n</plist>\n`) : s;
}, 'iOS permissions and Files access');

// iOS: speak even when the silent switch is on
patch('ios/App/App/AppDelegate.swift', s => {
  if (s.includes('AVAudioSession')) return s;
  s = s.replace('import UIKit', 'import UIKit\nimport AVFoundation');
  return s.replace(/(didFinishLaunchingWithOptions[^{]*\{)/,
    `$1\n        // Nattermate is a voice: play speech even when the silent switch is on\n        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.duckOthers])\n        try? AVAudioSession.sharedInstance().setActive(true)`);
}, 'iOS silent switch');

// Android: microphone permission for recording voices
patch('android/app/src/main/AndroidManifest.xml', s => {
  let add = '';
  for (const p of ['android.permission.RECORD_AUDIO', 'android.permission.MODIFY_AUDIO_SETTINGS'])
    if (!s.includes(p)) add += `    <uses-permission android:name="${p}" />\n`;
  return add ? s.replace(/(<manifest[^>]*>\s*)/, `$1\n${add}`) : s;
}, 'Android microphone permission');

// Android 11+: let the app see the camera app, or "Take a photo" falls back to the gallery
patch('android/app/src/main/AndroidManifest.xml', s => s.includes('android.media.action.IMAGE_CAPTURE') ? s :
  s.replace('</manifest>', `    <queries>\n        <intent>\n            <action android:name="android.media.action.IMAGE_CAPTURE" />\n        </intent>\n    </queries>\n</manifest>`), 'Android camera access');

// App icon colours (Settings, Display): one launcher alias per colour on Android, alternate icon sets on iOS.
// The pictures come from scripts/make_icons.py. Keep the names in step with ICON_COLS in index.html.
const ICONS = ['Blue', 'Purple', 'Berry', 'Orange', 'Green', 'Charcoal'];
patch('android/app/src/main/AndroidManifest.xml', s => {
  if (s.includes('android:name=".IconTeal"')) return s;
  const launcher = /\s*<intent-filter>\s*<action android:name="android\.intent\.action\.MAIN" \/>\s*<category android:name="android\.intent\.category\.LAUNCHER" \/>\s*<\/intent-filter>\s*(<\/activity>)/;
  if (!launcher.test(s)) return s;
  s = s.replace(launcher, '\n        $1');
  const alias = (n, on, icon) => `
        <activity-alias
            android:name=".Icon${n}"
            android:enabled="${on}"
            android:exported="true"
            android:icon="@mipmap/${icon}"
            android:roundIcon="@mipmap/${icon}_round"
            android:label="@string/app_name"
            android:targetActivity=".MainActivity">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity-alias>`;
  return s.replace('</activity>', '</activity>\n' + alias('Teal', true, 'ic_launcher') + ICONS.map(n => alias(n, false, 'ic_launcher_' + n.toLowerCase())).join(''));
}, 'Android icon colours');
patch('ios/App/App.xcodeproj/project.pbxproj', s => s.includes('ASSETCATALOG_COMPILER_ALTERNATE_APPICON_NAMES') ? s :
  s.replace(/^(\s*)ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;$/gm,
    `$1ASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;\n$1ASSETCATALOG_COMPILER_ALTERNATE_APPICON_NAMES = "${ICONS.map(n => 'Icon' + n).join(' ')}";\n$1ASSETCATALOG_COMPILER_INCLUDE_ALL_APPICON_ASSETS = YES;`), 'iOS icon colours');

console.log(done.length ? `Patched: ${done.join(', ')}` : 'Nothing new to patch.');
