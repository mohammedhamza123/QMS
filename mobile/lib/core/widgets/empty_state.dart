import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';

class EmptyState extends StatelessWidget {
  const EmptyState({
    super.key,
    required this.title,
    this.message,
    this.icon = Icons.inbox_outlined,
  });

  static const double _discSize = 72;
  static const double _iconSize = 32;
  static const double _wash = 0.08;
  static const double _rise = 8;

  final String title;
  final String? message;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Center(
      child: Padding(
        padding: const EdgeInsetsDirectional.all(AppSpacing.lg),
        child:
            Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    _IconDisc(
                      icon: icon,
                      color: scheme.primary,
                      wash: scheme.primary.withValues(alpha: _wash),
                    ),
                    const SizedBox(height: AppSpacing.md),
                    Text(
                      title,
                      style: Theme.of(context).textTheme.titleMedium,
                      textAlign: TextAlign.center,
                    ),
                    if (message != null) ...[
                      const SizedBox(height: AppSpacing.xs),
                      Text(
                        message!,
                        style: Theme.of(context).textTheme.bodyMedium,
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ],
                )
                .animate()
                .fadeIn(duration: AppMotion.pageEnter, curve: AppMotion.enter)
                .moveY(
                  begin: _rise,
                  end: 0,
                  duration: AppMotion.pageEnter,
                  curve: AppMotion.enter,
                ),
      ),
    );
  }
}

class _IconDisc extends StatelessWidget {
  const _IconDisc({
    required this.icon,
    required this.color,
    required this.wash,
  });

  final IconData icon;
  final Color color;
  final Color wash;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(color: wash, shape: BoxShape.circle),
      child: SizedBox(
        width: EmptyState._discSize,
        height: EmptyState._discSize,
        child: Icon(icon, size: EmptyState._iconSize, color: color),
      ),
    );
  }
}
