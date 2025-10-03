import 'package:flutter/material.dart';

class SoftBackdrop extends StatelessWidget {
  const SoftBackdrop({super.key, required this.child});

  static const double _wash = 0.1;
  static const double _fadeStop = 0.42;

  final Widget child;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DecoratedBox(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [
            scheme.primary.withValues(alpha: _wash),
            scheme.surface,
            scheme.surface,
          ],
          stops: const [0, _fadeStop, 1],
        ),
      ),
      child: child,
    );
  }
}
