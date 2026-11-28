# Pendulum Simulator - Flutter Version

Simulation de pendule multiple sans frottement avec tracé des articulations.

## Fonctionnalités

- ✅ Pendule multiple (1 à 10 articulations)
- ✅ Physique exacte (équations de Lagrange + RK4)
- ✅ **Zéro frottement** - énergie conservée
- ✅ Position initiale par toucher/glisser
- ✅ Tracés colorés par articulation (durée réglable 1-10s)
- ✅ Panneau de contrôle latéral
- ✅ Affichage énergie totale en temps réel
- ✅ Boutons : Réinitialiser, Aléatoire
- ✅ Interface tactile optimisée mobile

## Prérequis

- Flutter SDK ≥ 3.16
- Android Studio / VS Code avec extensions Flutter & Dart
- JDK 17+
- Android SDK (API 21+)

## Installation

```bash
# 1. Récupérer les dépendances
flutter pub get

# 2. Vérifier la config
flutter doctor
```

## Test sur PC (Desktop)

```bash
flutter run -d windows
# ou
flutter run -d linux
# ou
flutter run -d macos
```

## Build APK Android

```bash
# APK debug
flutter build apk --debug

# APK release (optimisé, signé)
flutter build apk --release

# APK split par architecture (plus petit)
flutter build apk --split-per-abi --release
```

L'APK sera dans `build/app/outputs/flutter-apk/`

## Build App Bundle (pour Play Store)

```bash
flutter build appbundle --release
```

Le `.aab` sera dans `build/app/outputs/bundle/release/`

## Structure du projet

```
pendulum_simulator/
├── lib/
│   └── main.dart          # Application complète (physique + UI)
├── android/               # Configuration Android native
├── pubspec.yaml           # Dépendances Flutter
└── README_FLUTTER.md      # Ce fichier
```

## Physique implémentée

- **Équations de Lagrange** pour système de pendules couplés
- **Intégration Runge-Kutta 4** (ordre 4, stable, conservateur d'énergie)
- **Matrice de masse** et forces de Coriolis/centrifuges exactes
- **Résolution Gauss-Jordan** pour M·a = F
- **Conservation d'énergie** vérifiée en temps réel

## Contrôles tactiles

- **Glisser une boule** : définit position initiale (vitesse = 0)
- **Slider articulations** : 1 à 10 joints
- **Tracés ON/OFF** : affiche/masque l'historique
- **Durée tracés** : 1-10 secondes d'historique
- **Réinitialiser** : stoppe le mouvement, garde positions
- **Aléatoire** : nouvelles positions aléatoires

## Personnalisation

Dans `lib/main.dart` :
- `GRAVITY` : gravité (défaut 9.81)
- `DT` : pas de temps simulation (défaut 1/60)
- `lengths` / `masses` : longueurs/masses par articulation
- Couleurs HSV dans `generateJointColors()`