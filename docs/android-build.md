# Android Build — SocialHub AI

## App identity
- Package: `com.gauravdev95.socialhubai`, version 0.3.0 (versionCode 2), Expo SDK 58, React Native 0.88.2.
- Icon: `mobile/assets/icon.png` (1024x1024, designed hub mark — violet/blue on dark charcoal), adaptive icon `mobile/assets/adaptive-icon.png`, splash `mobile/assets/splash.png` (1280x720).
- Permissions: INTERNET, READ_EXTERNAL_STORAGE, READ_MEDIA_IMAGES, READ_MEDIA_VIDEO.

## EAS Build (recommended — cloud build, avoids the local Gradle proxy block)
`mobile/eas.json` is configured (`preview` profile builds an APK, `production` an app bundle).
```bash
npm install -g eas-cli        # verified installable: eas-cli 28.3.1
cd mobile
eas login                     # REQUIRES an Expo account — see blocker below
eas build -p android --profile preview
# Download the APK from the EAS dashboard, then:
~/android-sdk/platform-tools/adb install -r app-debug.apk
```
**Built 13 Dec 2026 (finished 11:40 IST).** Expo account `gauravyadav95` is connected via a stored access token (custom.expo connector; helper `~/workspace/custom-connectors/custom.expo/bin/expo.py`, use `expo.py eas <args>` — it sets `EXPO_TOKEN` to the surrogate). Project linked as `@gauravyadav95/socialhub-ai`, projectId `1e9c8b37-6373-4b33-9391-a8add73e6d36` (in `mobile/app.json` `extra.eas.projectId`; `eas init` needed `--account gauravyadav95` and the manual app.json edit because `app.config.js` is dynamic). Build `e0bf410a-7de6-4ce3-95f3-7ad29bf968f1` (preview, commit `6f8af09`) finished successfully. APK: `socialhub-ai-v0.3.0.apk` in the repo root, 86 MB, verified (`aapt2 dump badging`: `com.gauravdev95.socialhubai`, versionCode 2, versionName 0.3.0). Download URL: https://expo.dev/artifacts/eas/dOgPdnCOcctYYxnZQS3CPWLAAWOLv5PSHZ9ZMNuuHhY.apk — rebuild with `cd mobile && expo.py eas build -p android --profile preview --non-interactive --no-wait` (from `~/workspace/custom-connectors/custom.expo/bin/`). Do NOT create an Expo account on the user's behalf and do NOT ask for an Expo password in chat.
- First EAS attempt `b75206fd` errored in 12 s: EAS runs strict `npm ci`, which failed ERESOLVE on `@types/react ~19.0.10` vs react-native 0.88.2 peer `^19.1.1` and on `react-native-worklets ^0.14.1` vs reanimated 4.7.1 peer `0.13.x`. Fixed in commit `6f8af09` (`@types/react ~19.2.0`, `react-native-worklets ~0.13.2`, `mobile/.npmrc` with `legacy-peer-deps=true`); strict `npm ci` verified in a clean copy before rebuilding.
- Transient upload failures ("socket hang up" to keystore.expo.dev / storage.googleapis.com through the egress proxy) succeeded on retry; a fingerprint-upload hang-up on the successful build was non-fatal.
- Not yet tested on a real phone.

## Backend URL for the APK
The app stores its API base URL in SecureStore (Settings screen). Defaults:
emulator `http://10.0.2.2:8000`. A physical device must use the computer's LAN IP
(e.g. `http://192.168.1.5:8000`) or a reachable HTTPS backend URL. **Never use
`localhost` as the production API URL** — on the phone it means the phone itself.

## Local debug build (no EAS, no Docker)
```bash
cd mobile
npm install --legacy-peer-deps
npx expo prebuild --platform android --clean   # generates mobile/android/
export JAVA_HOME=~/jdk17 ANDROID_HOME=~/android-sdk ANDROID_SDK_ROOT=~/android-sdk
~/gradle/gradle-9.4.1/bin/gradle :app:assembleDebug   # or ./gradlew (downloads Gradle 9.4.1)
# APK: mobile/android/app/build/outputs/apk/debug/app-debug.apk
```
Notes:
- Gradle 9.4.1 was downloaded with curl (services.gradle.org works via the egress proxy); the wrapper's own Java download path is unreliable behind this proxy — use the pre-downloaded Gradle at `~/gradle/gradle-9.4.1/bin/gradle`.
- **Blocked on this VM (proven 13 Dec 2026):** Gradle's Java HTTP client cannot download anything through the egress proxy — a plain-Java `HttpURLConnection` test (`/tmp/ProxyTest.java`) times out on read while curl to the same URL returns 200. Fixes already applied and verified: IPv4 forced (`-Djava.net.preferIPv4Stack=true`, `GRADLE_USER_HOME=/home/hatch/.gradle`), Gradle 9.4.1 pre-downloaded with curl, Hatch egress CA imported into the JDK cacerts, authenticated proxy systemProps supplied. The remaining failure is `org.gradle.toolchains.foojay-resolver-convention:1.0.0` unresolvable from every repo. Build on a machine with direct internet, or use EAS Build (`eas build -p android --profile preview`).
- Release build (not attempted in this phase): create a signing keystore, set `android/app/build.gradle` signing config, run `:app:assembleRelease`. Never commit a keystore or its passwords.

## Install on a device
```bash
~/android-sdk/platform-tools/adb install -r mobile/android/app/build/outputs/apk/debug/app-debug.apk
```
The debug APK talks to the backend at the API URL set in Settings (emulator: http://10.0.2.2:8000; physical device: the PC's LAN IP).
