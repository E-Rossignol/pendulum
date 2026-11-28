import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:vector_math/vector_math_64.dart';

/// Constantes physiques
const double GRAVITY = 9.81;
const double DT = 1 / 60; // 60 FPS pour la simulation

void main() {
  runApp(const PendulumApp());
}

class PendulumApp extends StatelessWidget {
  const PendulumApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Pendule Multiple',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF64B5F6),
          secondary: Color(0xFF81C784),
          surface: Color(0xFF12121A),
          background: Color(0xFF0D0D1A),
        ),
        scaffoldBackgroundColor: const Color(0xFF0D0D1A),
      ),
      home: const PendulumScreen(),
    );
  }
}

/// Moteur physique pour pendule multiple (équations de Lagrange + RK4)
class PendulumPhysics {
  int numJoints;
  final List<double> lengths;
  final List<double> masses;
  final List<double> angles;
  final List<double> velocities;
  final List<List<Offset>> trajectories;
  int maxTrajectoryPoints;

  PendulumPhysics({
    required this.numJoints,
    List<double>? lengths,
    List<double>? masses,
  })  : lengths = lengths ?? List.filled(10, 1.0),
        masses = masses ?? List.filled(10, 1.0),
        angles = List.filled(10, 0.0),
        velocities = List.filled(10, 0.0),
        trajectories = List.generate(10, (_) => <Offset>[]),
        maxTrajectoryPoints = 500;

  void setInitialAngles(List<double> newAngles) {
    for (int i = 0; i < numJoints; i++) {
      angles[i] = newAngles[i];
      velocities[i] = 0.0;
      trajectories[i].clear();
    }
  }

  List<Offset> getPositions(Offset origin, double scale) {
    final positions = <Offset>[];
    double x = origin.dx;
    double y = origin.dy;
    for (int i = 0; i < numJoints; i++) {
      x += lengths[i] * scale * math.sin(angles[i]);
      y += lengths[i] * scale * math.cos(angles[i]);
      positions.add(Offset(x, y));
    }
    return positions;
  }

  void step() {
    // RK4 integration
    final k1v = _computeAccelerations(angles, velocities);
    final k1a = List<double>.from(velocities);

    final angles2 = List.generate(numJoints, (i) => angles[i] + 0.5 * DT * k1a[i]);
    final vel2 = List.generate(numJoints, (i) => velocities[i] + 0.5 * DT * k1v[i]);
    final k2v = _computeAccelerations(angles2, vel2);
    final k2a = List<double>.from(vel2);

    final angles3 = List.generate(numJoints, (i) => angles[i] + 0.5 * DT * k2a[i]);
    final vel3 = List.generate(numJoints, (i) => velocities[i] + 0.5 * DT * k2v[i]);
    final k3v = _computeAccelerations(angles3, vel3);
    final k3a = List<double>.from(vel3);

    final angles4 = List.generate(numJoints, (i) => angles[i] + DT * k3a[i]);
    final vel4 = List.generate(numJoints, (i) => velocities[i] + DT * k3v[i]);
    final k4v = _computeAccelerations(angles4, vel4);
    final k4a = List<double>.from(vel4);

    for (int i = 0; i < numJoints; i++) {
      angles[i] += DT / 6 * (k1a[i] + 2 * k2a[i] + 2 * k3a[i] + k4a[i]);
      velocities[i] += DT / 6 * (k1v[i] + 2 * k2v[i] + 2 * k3v[i] + k4v[i]);
    }

    // Enregistrer trajectoires
    final positions = getPositions(Offset.zero, 1.0);
    for (int i = 0; i < numJoints; i++) {
      trajectories[i].add(positions[i]);
      if (trajectories[i].length > maxTrajectoryPoints) {
        trajectories[i].removeAt(0);
      }
    }
  }

  List<double> _computeAccelerations(List<double> ang, List<double> vel) {
    final n = numJoints;
    final acc = List<double>.filled(n, 0.0);

    // Matrice de masse M et vecteur forces F
    final M = List.generate(n, (_) => List<double>.filled(n, 0.0));
    final F = List<double>.filled(n, 0.0);

    for (int i = 0; i < n; i++) {
      for (int j = 0; j < n; j++) {
        double mij = 0.0;
        for (int k = math.max(i, j); k < n; k++) {
          mij += masses[k] * lengths[i] * lengths[j] * math.cos(ang[i] - ang[j]);
        }
        M[i][j] = mij;
      }

      double fi = 0.0;
      for (int k = i; k < n; k++) {
        fi -= masses[k] * GRAVITY * lengths[i] * math.sin(ang[i]);
      }

      for (int j = 0; j < n; j++) {
        for (int k = math.max(i, j); k < n; k++) {
          fi -= masses[k] * lengths[i] * lengths[j] * vel[j] * vel[j] * math.sin(ang[i] - ang[j]);
          if (i != j) {
            fi += masses[k] * lengths[i] * lengths[j] * vel[i] * vel[j] * math.sin(ang[i] - ang[j]);
          }
        }
      }
      F[i] = fi;
    }

    // Résolution M * a = F par élimination de Gauss-Jordan
    final aug = List.generate(n, (i) => [...M[i], F[i]]);

    for (int col = 0; col < n; col++) {
      // Pivot
      int maxRow = col;
      for (int row = col + 1; row < n; row++) {
        if (aug[row][col].abs() > aug[maxRow][col].abs()) {
          maxRow = row;
        }
      }
      if (maxRow != col) {
        final tmp = aug[col];
        aug[col] = aug[maxRow];
        aug[maxRow] = tmp;
      }

      double pivot = aug[col][col];
      if (pivot.abs() < 1e-10) pivot = 1e-10;
      for (int j = col; j <= n; j++) {
        aug[col][j] /= pivot;
      }

      for (int row = 0; row < n; row++) {
        if (row != col) {
          double factor = aug[row][col];
          for (int j = col; j <= n; j++) {
            aug[row][j] -= factor * aug[col][j];
          }
        }
      }
    }

    for (int i = 0; i < n; i++) {
      acc[i] = aug[i][n];
    }
    return acc;
  }

  double computeTotalEnergy() {
    double totalEnergy = 0.0;
    final positions = getPositions(Offset.zero, 1.0);

    for (int i = 0; i < numJoints; i++) {
      // Vitesse effective du point i (somme vectorielle des vitesses angulaires)
      double vx = 0.0;
      double vy = 0.0;
      for (int j = 0; j <= i; j++) {
        vx += lengths[j] * velocities[j] * math.cos(angles[j]);
        vy += lengths[j] * velocities[j] * math.sin(angles[j]);
      }
      final ke = 0.5 * masses[i] * (vx * vx + vy * vy);

      // Énergie potentielle (hauteur relative)
      final pe = masses[i] * GRAVITY * positions[i].dy;

      totalEnergy += ke + pe;
    }
    return totalEnergy;
  }
}

/// Couleurs HSV pour les articulations
List<Color> generateJointColors(int count) {
  final colors = <Color>[];
  for (int i = 0; i < count; i++) {
    final hue = (i * 0.618033988749895) % 1.0;
    colors.append(HSVColor.fromAHSV(1.0, hue * 360, 0.8, 1.0).toColor());
  }
  return colors;
}

class PendulumScreen extends StatefulWidget {
  const PendulumScreen({super.key});

  @override
  State<PendulumScreen> createState() => _PendulumScreenState();
}

class _PendulumScreenState extends State<PendulumScreen> with TickerProviderStateMixin {
  late final PendulumPhysics _physics;
  late final List<Color> _jointColors;
  int _numJoints = 3;
  bool _showTrajectories = true;
  double _trailDuration = 3.0; // secondes
  int _draggingJoint = -1;
  Offset? _dragAnchor;
  String _energyText = 'Énergie totale: --';

  @override
  void initState() {
    super.initState();
    _physics = PendulumPhysics(numJoints: 3);
    _jointColors = generateJointColors(10);
    _randomizePositions();

    // Boucle de simulation 60 FPS
    Future.doWhile(() async {
      await Future.delayed(const Duration(milliseconds: 16)); // ~60 FPS
      if (mounted) {
        setState(() {
          _physics.step();
          _energyText = 'Énergie totale: ${_physics.computeTotalEnergy().toStringAsFixed(3)} J';
        });
      }
      return mounted;
    });
  }

  void _randomizePositions() {
    final rand = math.Random();
    final angles = List.generate(_numJoints, (_) => rand.nextDouble() * math.pi - math.pi / 2);
    _physics.setInitialAngles(angles);
  }

  void _resetPositions() {
    for (int i = 0; i < _physics.numJoints; i++) {
      _physics.velocities[i] = 0.0;
      _physics.trajectories[i].clear();
    }
  }

  void _setNumJoints(int n) {
    setState(() {
      _numJoints = n.clamp(1, 10);
      _physics.numJoints = _numJoints;
      _randomizePositions();
    });
  }

  void _toggleTrajectories() {
    setState(() {
      _showTrajectories = !_showTrajectories;
    });
  }

  void _setTrailDuration(double seconds) {
    setState(() {
      _trailDuration = seconds;
      _physics.maxTrajectoryPoints = (seconds * 60).round();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          // Zone de dessin du pendule
          Expanded(
            child: GestureDetector(
              onPanDown: _onPanDown,
              onPanUpdate: _onPanUpdate,
              onPanEnd: _onPanEnd,
              child: CustomPaint(
                painter: _PendulumPainter(
                  physics: _physics,
                  jointColors: _jointColors,
                  showTrajectories: _showTrajectories,
                  draggingJoint: _draggingJoint,
                ),
                size: Size.infinite,
              ),
            ),
          ),

          // Panneau de contrôle
          Container(
            width: 280,
            decoration: BoxDecoration(
              color: const Color(0xFF12121A).withOpacity(0.95),
              border: Border(
                left: BorderSide(color: Colors.white.withOpacity(0.1), width: 1),
              ),
            ),
            child: SafeArea(
              child: SingleChildScrollView(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Titre
                    const Text(
                      'PENDULE MULTIPLE',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                        letterSpacing: 1.2,
                      ),
                    ),
                    const SizedBox(height: 24),

                    // Nombre d'articulations
                    const Text(
                      'Nombre d\'articulations',
                      style: TextStyle(fontSize: 14, color: Colors.white70),
                    ),
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        Expanded(
                          child: Slider(
                            value: _numJoints.toDouble(),
                            min: 1,
                            max: 10,
                            divisions: 9,
                            label: _numJoints.toString(),
                            activeColor: const Color(0xFF64B5F6),
                            onChanged: (v) => _setNumJoints(v.round()),
                          ),
                        ),
                        Text(
                          '$_numJoints',
                          style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.white),
                        ),
                      ],
                    ),
                    const SizedBox(height: 24),

                    // Tracés
                    Row(
                      children: [
                        Expanded(
                          child: ElevatedButton.icon(
                            icon: Icon(_showTrajectories ? Icons.visibility : Icons.visibility_off),
                            label: Text(_showTrajectories ? 'Tracés: ON' : 'Tracés: OFF'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: _showTrajectories
                                  ? const Color(0xFF33691E)
                                  : const Color(0xFF616161),
                              foregroundColor: Colors.white,
                              padding: const EdgeInsets.symmetric(vertical: 12),
                            ),
                            onPressed: _toggleTrajectories,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 24),

                    // Durée des tracés
                    const Text(
                      'Durée des tracés (secondes)',
                      style: TextStyle(fontSize: 14, color: Colors.white70),
                    ),
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        Expanded(
                          child: Slider(
                            value: _trailDuration,
                            min: 1,
                            max: 10,
                            divisions: 18,
                            label: '${_trailDuration.toStringAsFixed(1)}s',
                            activeColor: const Color(0xFF81C784),
                            onChanged: _setTrailDuration,
                          ),
                        ),
                        Text(
                          '${_trailDuration.toStringAsFixed(1)}s',
                          style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.white),
                        ),
                      ],
                    ),
                    const SizedBox(height: 24),

                    // Bouton réinitialiser
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        icon: const Icon(Icons.refresh),
                        label: const Text('Réinitialiser positions'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xFFC62828),
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 14),
                        ),
                        onPressed: _resetPositions,
                      ),
                    ),
                    const SizedBox(height: 12),

                    // Bouton aléatoire
                    SizedBox(
                      width: double.infinity,
                      child: ElevatedButton.icon(
                        icon: const Icon(Icons.shuffle),
                        label: const Text('Positions aléatoires'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xFF1565C0),
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 14),
                        ),
                        onPressed: _randomizePositions,
                      ),
                    ),
                    const SizedBox(height: 24),

                    // Info énergie
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.white.withOpacity(0.05),
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(color: Colors.white.withOpacity(0.1)),
                      ),
                      child: Text(
                        _energyText,
                        style: const TextStyle(
                          fontSize: 14,
                          fontFamily: 'monospace',
                          color: Color(0xFF81C784),
                        ),
                      ),
                    ),
                    const SizedBox(height: 24),

                    // Instructions
                    const Text(
                      '• Touchez une boule pour la déplacer\n• Pas de frottement = énergie constante\n• Tracés montrent l\'histoire du mouvement',
                      style: TextStyle(fontSize: 12, color: Colors.white54, height: 1.5),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _onPanDown(DragDownDetails details) {
    final size = MediaQuery.of(context).size;
    final canvasWidth = size.width - 280;
    final anchor = Offset(canvasWidth / 2, 50);
    final positions = _physics.getPositions(anchor, 150);

    for (int i = 0; i < _physics.numJoints; i++) {
      final dx = details.localPosition.dx - positions[i].dx;
      final dy = details.localPosition.dy - positions[i].dy;
      if (dx * dx + dy * dy < 30 * 30) {
        _draggingJoint = i;
        _dragAnchor = i == 0 ? anchor : positions[i - 1];
        break;
      }
    }
  }

  void _onPanUpdate(DragUpdateDetails details) {
    if (_draggingJoint >= 0 && _dragAnchor != null) {
      final newAngle = math.atan2(
        details.localPosition.dx - _dragAnchor!.dx,
        details.localPosition.dy - _dragAnchor!.dy,
      );
      setState(() {
        _physics.angles[_draggingJoint] = newAngle;
        _physics.velocities[_draggingJoint] = 0.0;
      });
    }
  }

  void _onPanEnd(DragEndDetails details) {
    _draggingJoint = -1;
    _dragAnchor = null;
  }
}

class _PendulumPainter extends CustomPainter {
  final PendulumPhysics physics;
  final List<Color> jointColors;
  final bool showTrajectories;
  final int draggingJoint;

  _PendulumPainter({
    required this.physics,
    required this.jointColors,
    required this.showTrajectories,
    required this.draggingJoint,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final scale = 150.0;
    final anchor = Offset(size.width / 2, 50);

    // Point d'ancrage
    final anchorPaint = Paint()
      ..color = const Color(0xFF808099)
      ..style = PaintingStyle.fill;
    canvas.drawCircle(anchor, 8, anchorPaint);

    // Support
    final supportPaint = Paint()
      ..color = const Color(0xFF666680)
      ..style = PaintingStyle.fill;
    canvas.drawRect(
      Rect.fromCenter(center: Offset(anchor.dx, anchor.dy + 11), width: 80, height: 6),
      supportPaint,
    );

    final positions = physics.getPositions(anchor, scale);

    // Tracés (trajectoires)
    if (showTrajectories) {
      for (int i = 0; i < physics.numJoints; i++) {
        final traj = physics.trajectories[i];
        if (traj.length > 1) {
          final color = jointColors[i % jointColors.length].withOpacity(0.3);
          final path = Path();
          path.moveTo(anchor.dx + traj[0].dx * scale, anchor.dy + traj[0].dy * scale);
          for (int j = 1; j < traj.length; j++) {
            path.lineTo(anchor.dx + traj[j].dx * scale, anchor.dy + traj[j].dy * scale);
          }
          final paint = Paint()
            ..color = color
            ..strokeWidth = 1.5
            ..style = PaintingStyle.stroke
            ..strokeCap = StrokeCap.round;
          canvas.drawPath(path, paint);
        }
      }
    }

    // Barres du pendule
    final rodPaint = Paint()
      ..color = const Color(0xFFB3B3CC)
      ..strokeWidth = 3
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    Offset prev = anchor;
    for (final pos in positions) {
      canvas.drawLine(prev, pos, rodPaint);
      prev = pos;
    }

    // Articulations
    for (int i = 0; i < physics.numJoints; i++) {
      final pos = positions[i];
      final color = jointColors[i % jointColors.length];
      final radius = (i == draggingJoint) ? 16.0 : 12.0;

      // Boule
      final ballPaint = Paint()..color = color;
      canvas.drawCircle(pos, radius, ballPaint);

      // Bordure blanche
      final borderPaint = Paint()
        ..color = Colors.white.withOpacity(0.8)
        ..strokeWidth = 2
        ..style = PaintingStyle.stroke;
      canvas.drawCircle(pos, radius, borderPaint);
    }
  }

  @override
  bool shouldRepaint(covariant _PendulumPainter oldDelegate) {
    return oldDelegate.physics != physics ||
        oldDelegate.showTrajectories != showTrajectories ||
        oldDelegate.draggingJoint != draggingJoint;
  }
}