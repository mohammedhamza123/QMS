import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import '../theme/app_spacing.dart';
import '../theme/institution_accent.dart';
import 'meridian_pulse.dart';

class InstitutionDirectoryCard extends StatelessWidget {
  const InstitutionDirectoryCard({
    super.key,
    required this.name,
    required this.address,
    required this.category,
    required this.queueLoad,
    required this.estimatedWaitMinutes,
    required this.onTap,
  });

  final String name;
  final String address;
  final String category;
  final String queueLoad;
  final int estimatedWaitMinutes;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final accent = InstitutionAccent.forCategory(category);
    final textTheme = Theme.of(context).textTheme;

    return Material(
      color: AppColors.parchment,
      child: InkWell(
        onTap: onTap,
        child: Container(
          decoration: BoxDecoration(
            border: Border(
              right: BorderSide(color: accent, width: 4),
              bottom: const BorderSide(color: AppColors.divider),
            ),
          ),
          padding: const EdgeInsets.all(AppSpacing.md),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                width: 52,
                height: 52,
                decoration: BoxDecoration(
                  color: accent.withValues(alpha: 0.12),
                  borderRadius: BorderRadius.circular(AppSpacing.sm + 2),
                ),
                child: Icon(
                  InstitutionAccent.categoryIcon(category),
                  color: accent,
                  size: 26,
                ),
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            name,
                            style: textTheme.titleMedium,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                        const SizedBox(width: AppSpacing.sm),
                        QueueLoadBadge(loadLevel: queueLoad),
                      ],
                    ),
                    const SizedBox(height: AppSpacing.xs),
                    Text(
                      InstitutionAccent.categoryLabel(category),
                      style: textTheme.labelMedium?.copyWith(color: accent),
                    ),
                    const SizedBox(height: AppSpacing.xs),
                    Text(
                      address,
                      style: textTheme.bodySmall,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    if (estimatedWaitMinutes > 0) ...[
                      const SizedBox(height: AppSpacing.sm),
                      Text(
                        'انتظار تقريبي: $estimatedWaitMinutes د',
                        style: textTheme.bodySmall?.copyWith(
                          color: AppColors.slateMuted,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
              const SizedBox(width: AppSpacing.sm),
              Icon(Icons.chevron_left, color: AppColors.slateMuted, size: 20),
            ],
          ),
        ),
      ),
    );
  }
}
