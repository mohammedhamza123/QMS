import 'package:flutter/material.dart';

import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';
import 'press_scale.dart';

enum AppButtonVariant { primary, secondary, text }

class AppButton extends StatelessWidget {
  const AppButton({
    super.key,
    required this.label,
    required this.onPressed,
    this.isLoading = false,
    this.variant = AppButtonVariant.primary,
    this.icon,
    this.expand = true,
  });

  final String label;
  final VoidCallback? onPressed;
  final bool isLoading;
  final AppButtonVariant variant;
  final IconData? icon;
  final bool expand;

  static const double _loaderSize = 20;
  static const double _loaderStroke = 2;

  @override
  Widget build(BuildContext context) {
    final enabled = onPressed != null && !isLoading;
    final child = _ButtonLabel(
      label: label,
      isLoading: isLoading,
      icon: icon,
      variant: variant,
    );
    final minimumSize = expand
        ? const Size.fromHeight(AppSpacing.touchTarget)
        : const Size(AppSpacing.touchTarget, AppSpacing.touchTarget);

    return PressScale(
      enabled: enabled,
      child: switch (variant) {
        AppButtonVariant.primary => FilledButton(
          onPressed: enabled ? onPressed : null,
          style: FilledButton.styleFrom(minimumSize: minimumSize),
          child: child,
        ),
        AppButtonVariant.secondary => OutlinedButton(
          onPressed: enabled ? onPressed : null,
          style: OutlinedButton.styleFrom(minimumSize: minimumSize),
          child: child,
        ),
        AppButtonVariant.text => TextButton(
          onPressed: enabled ? onPressed : null,
          style: TextButton.styleFrom(minimumSize: minimumSize),
          child: child,
        ),
      },
    );
  }
}

class _ButtonLabel extends StatelessWidget {
  const _ButtonLabel({
    required this.label,
    required this.isLoading,
    required this.variant,
    this.icon,
  });

  static const double _iconSize = 18;

  final String label;
  final bool isLoading;
  final AppButtonVariant variant;
  final IconData? icon;

  @override
  Widget build(BuildContext context) {
    return AnimatedSize(
      duration: AppMotion.press,
      curve: AppMotion.enter,
      child: AnimatedSwitcher(
        duration: AppMotion.press,
        switchInCurve: AppMotion.enter,
        switchOutCurve: AppMotion.exit,
        child: isLoading ? _loader(context) : _content(),
      ),
    );
  }

  Widget _loader(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final color = variant == AppButtonVariant.primary
        ? scheme.onPrimary
        : scheme.primary;
    return SizedBox(
      key: const ValueKey<String>('loading'),
      width: AppButton._loaderSize,
      height: AppButton._loaderSize,
      child: CircularProgressIndicator(
        strokeWidth: AppButton._loaderStroke,
        color: color,
      ),
    );
  }

  Widget _content() {
    if (icon == null) return Text(label, key: ValueKey<String>(label));
    return Row(
      key: ValueKey<String>(label),
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: _iconSize),
        const SizedBox(width: AppSpacing.sm),
        Text(label),
      ],
    );
  }
}
