#!/usr/bin/env bash
# setup-vm-emulator.sh — 在 187.201 (10.117.187.201) 装 Android SDK + API34 镜像（后台）
set -e
export ANDROID_HOME=$HOME/android-sdk
mkdir -p $ANDROID_HOME/cmdline-tools
cd /tmp
curl -sSO https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
unzip -qo commandlinetools-linux-11076708_latest.zip -d /tmp/clt
rm -rf $ANDROID_HOME/cmdline-tools/latest
mv /tmp/clt/commandlinetools-linux $ANDROID_HOME/cmdline-tools/latest
yes | $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --licenses > /tmp/lic.log 2>&1 || true
nohup $ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --sdk_root=$ANDROID_HOME \
  "platform-tools" "emulator" "system-images;android-34;google_apis;x86_64" \
  > /tmp/sdk-install.log 2>&1 &
echo "BG_PID=$!"
echo "--- whatsapp apk reachability ---"
curl -sI --max-time 12 https://www.whatsapp.com/android/current/WhatsApp.apk | head -4