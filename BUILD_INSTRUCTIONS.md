# Instructions pour générer l'APK

## Option 1 : WSL (Windows Subsystem for Linux) - Recommandée

### 1. Installer WSL2
```powershell
# Dans PowerShell en admin
wsl --install
```
Redémarrer Windows.

### 2. Dans WSL (Ubuntu), installer les dépendances
```bash
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config \
    zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev \
    automake g++ mingw-w64

# Installer buildozer
pip3 install --user buildozer

# Ajouter au PATH
echo 'export PATH=$PATH:$HOME/.local/bin' >> ~/.bashrc
source ~/.bashrc
```

### 3. Copier le projet dans WSL
```bash
# Depuis Windows (PowerShell)
cp -r "C:\Users\erwan\Desktop\pendulum_simulator" ~/
cd ~/pendulum_simulator
```

### 4. Générer l'APK
```bash
buildozer -v android debug
```

La première fois, cela télécharge le SDK/NDK Android (~2-3 Go) et compile Python pour Android. Ça prend **15-30 minutes**.

L'APK sera dans `bin/pendulum_simulator-1.0.0-arm64-v8a-debug.apk`

### 5. Installer sur le téléphone
- Transférez l'APK sur votre téléphone (câble, email, cloud)
- Activez "Sources inconnues" dans les paramètres Android
- Installez l'APK

---

## Option 2 : GitHub Actions (Cloud - pas d'installation locale)

Créez `.github/workflows/build.yml` :

```yaml
name: Build APK

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - name: Build with Buildozer
      uses: ArtemSBulgakov/buildozer-action@v1
      with:
        workdir: .
        command: android debug
    - name: Upload APK
      uses: actions/upload-artifact@v4
      with:
        name: pendulum-apk
        path: bin/*.apk
```

Poussez sur GitHub → Actions → "Run workflow" → Téléchargez l'APK depuis les artifacts.

---

## Option 3 : Machine virtuelle Linux (VirtualBox/VMware)

1. Installez Ubuntu 22.04+ dans une VM
2. Suivez les étapes de l'Option 1 dans la VM

---

## Tester l'app sur PC avant build

```bash
# Dans WSL ou Linux
pip3 install kivy
python3 main.py
```

---

## Structure du projet

```
pendulum_simulator/
├── main.py              # Application principale
├── buildozer.spec       # Configuration Buildozer
└── BUILD_INSTRUCTIONS.md
```

---

## Fonctionnalités incluses

- ✅ Pendule multiple (1 à 10 articulations)
- ✅ Physique exacte (équations de Lagrange + RK4)
- ✅ **Zéro frottement** - énergie conservée
- ✅ Position initiale par toucher/glisser
- ✅ Tracés colorés par articulation (durée réglable 1-10s)
- ✅ Panneau de contrôle latéral
- ✅ Affichage énergie totale en temps réel
- ✅ Boutons : Réinitialiser, Aléatoire
- ✅ Interface tactile optimisée mobile