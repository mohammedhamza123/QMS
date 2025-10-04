import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';
import 'app_button.dart';

class ErrorState extends StatelessWidget {
  const ErrorState({super.key, required this.message, this.onRetry});

  static const double _discSize = 72;
  static const double _iconSize = 32;
  static const double _wash = 0.1;
  static const double _rise = 8;

  final String message;
  final VoidCallback? onRetry;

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
                    DecoratedBox(
                      decoration: BoxDecoration(
                        color: scheme.error.withValues(alpha: _wash),
                        shape: BoxShape.circle,
                      ),
                      child: SizedBox(
                        width: _discSize,
                        height: _discSize,
                        child: Icon(
                          Icons.cloud_off_outlined,
                          size: _iconSize,
                          color: scheme.error,
                        ),
                      ),
                    ),
                    const SizedBox(height: AppSpacing.md),
                    Text(
                      message,
                      style: Theme.of(context).textTheme.bodyLarge,
                      textAlign: TextAlign.center,
                    ),
                    if (onRetry != null) ...[
                      const SizedBox(height: AppSpacing.md),
                      AppButton(
                        label: 'إعادة المحاولة',
                        onPressed: onRetry,
                        icon: Icons.refresh,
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
