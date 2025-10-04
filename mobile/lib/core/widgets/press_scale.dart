import 'package:flutter/material.dart';

import '../theme/app_motion.dart';

const double _pressedScale = 0.98;

/// تصغير خفيف عند الضغط دون ابتلاع نقرة الزر الداخلي.
class PressScale extends StatefulWidget {
  const PressScale({super.key, required this.child, this.enabled = true});

  final Widget child;
  final bool enabled;

  @override
  State<PressScale> createState() => _PressScaleState();
}

class _PressScaleState extends State<PressScale> {
  bool _pressed = false;

  void _setPressed(bool value) {
    if (_pressed == value) return;
    setState(() => _pressed = value);
  }

  @override
  Widget build(BuildContext context) {
    return Listener(
      onPointerDown: widget.enabled ? (_) => _setPressed(true) : null,
      onPointerUp: widget.enabled ? (_) => _setPressed(false) : null,
      onPointerCancel: widget.enabled ? (_) => _setPressed(false) : null,
      child: AnimatedScale(
        scale: _pressed ? _pressedScale : 1,
        duration: AppMotion.press,
        curve: AppMotion.enter,
        child: widget.child,
      ),
    );
  }
}
