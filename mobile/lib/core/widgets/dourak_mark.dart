import 'package:flutter/material.dart';

import '../theme/app_colors.dart';

/// شعار دورك: ثلاث دوائر في طابور، والدائرة الحالية ذهبية.
class DourakMark extends StatelessWidget {
  const DourakMark({super.key, this.size = 84, this.inverted = false});

  final double size;
  final bool inverted;

  @override
  Widget build(BuildContext context) {
    return CustomPaint(
      size: Size.square(size),
      painter: _DourakPainter(inverted: inverted),
    );
  }
}

class _DourakPainter extends CustomPainter {
  const _DourakPainter({required this.inverted});

  static const double _canvas = 64;
  static const double _corner = 16;

  final bool inverted;

  @override
  void paint(Canvas canvas, Size size) {
    final scale = size.width / _canvas;
    canvas.scale(scale);
    _paintPlate(canvas);
    _paintQueue(canvas);
  }

  void _paintPlate(Canvas canvas) {
    final plate = Paint()..color = inverted ? AppColors.paper : AppColors.teal;
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(0, 0, _canvas, _canvas),
        const Radius.circular(_corner),
      ),
      plate,
    );
  }

  void _paintQueue(Canvas canvas) {
    final dot = inverted ? AppColors.teal : AppColors.paper;
    _circle(canvas, 46, 30, 9, AppColors.gold);
    _circle(canvas, 26, 30, 6.5, dot);
    _circle(canvas, 11, 30, 4.5, dot.withValues(alpha: 0.6));
    final bar = Paint()..color = dot.withValues(alpha: 0.35);
    canvas.drawRRect(
      RRect.fromRectAndRadius(
        const Rect.fromLTWH(10, 46, 44, 4),
        const Radius.circular(2),
      ),
      bar,
    );
  }

  void _circle(Canvas canvas, double x, double y, double radius, Color color) {
    canvas.drawCircle(Offset(x, y), radius, Paint()..color = color);
  }

  @override
  bool shouldRepaint(_DourakPainter oldDelegate) {
    return oldDelegate.inverted != inverted;
  }
}
