import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';

import '../constants/api_config.dart';
import '../scheduling/institution_schedule.dart';
import '../theme/app_spacing.dart';
import '../theme/app_surfaces.dart';
import '../theme/institution_accent.dart';
import '../theme/qms_colors.dart';
import 'institution_announcements.dart';
import 'press_scale.dart';
import 'status_badge.dart';

class OrgCard extends StatelessWidget {
  const OrgCard({
    super.key,
    required this.name,
    required this.category,
    required this.isActive,
    required this.opensAt,
    required this.closesAt,
    this.address,
    this.logoUrl,
    this.accentColor,
    this.announcements = const [],
    this.onOpen,
  });

  static const double _logoSize = 52;

  final String name;
  final String category;
  final bool isActive;
  final String opensAt;
  final String closesAt;
  final String? address;
  final String? logoUrl;
  final String? accentColor;
  final List<OrgAnnouncement> announcements;
  final VoidCallback? onOpen;

  @override
  Widget build(BuildContext context) {
    final accent =
        InstitutionAccent.tryParse(accentColor) ??
        InstitutionAccent.forCategory(category);
    final desk = InstitutionSchedule.status(
      isActive: isActive,
      opensAt: opensAt,
      closesAt: closesAt,
    );
    return PressScale(
      enabled: onOpen != null,
      child: DecoratedBox(
        decoration: AppSurfaces.card(Theme.of(context).colorScheme),
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: onOpen,
            borderRadius: BorderRadius.circular(AppRadius.lg),
            child: Padding(
              padding: const EdgeInsetsDirectional.all(AppSpacing.md),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _OrgCardHeader(
                    name: name,
                    category: category,
                    address: address,
                    logoUrl: logoUrl,
                    accent: accent,
                    desk: desk,
                    opensAt: opensAt,
                    closesAt: closesAt,
                  ),
                  if (announcements.isNotEmpty) ...[
                    const SizedBox(height: AppSpacing.md),
                    InstitutionAnnouncementsSection(
                      announcements: announcements,
                      accent: accent,
                    ),
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _OrgCardHeader extends StatelessWidget {
  const _OrgCardHeader({
    required this.name,
    required this.category,
    required this.logoUrl,
    required this.accent,
    required this.desk,
    required this.opensAt,
    required this.closesAt,
    this.address,
  });

  final String name;
  final String category;
  final String? address;
  final String? logoUrl;
  final Color accent;
  final DeskStatus desk;
  final String opensAt;
  final String closesAt;

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _OrgLogo(logoUrl: logoUrl, category: category, accent: accent),
        const SizedBox(width: AppSpacing.md),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(name, style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: AppSpacing.xs),
              Text(
                InstitutionAccent.categoryLabel(category),
                style: Theme.of(
                  context,
                ).textTheme.labelMedium?.copyWith(color: accent),
              ),
              if (address != null) ...[
                const SizedBox(height: AppSpacing.xs),
                Text(
                  address!,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
              const SizedBox(height: AppSpacing.xs),
              Text(
                'من $opensAt إلى $closesAt',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(width: AppSpacing.sm),
        _DeskBadge(desk: desk),
      ],
    );
  }
}

class _OrgLogo extends StatelessWidget {
  const _OrgLogo({
    required this.logoUrl,
    required this.category,
    required this.accent,
  });

  final String? logoUrl;
  final String category;
  final Color accent;

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(AppRadius.md),
      child: ColoredBox(
        color: accent.withValues(alpha: 0.12),
        child: SizedBox(
          width: OrgCard._logoSize,
          height: OrgCard._logoSize,
          child: _logoImage(accent),
        ),
      ),
    );
  }

  Widget _logoImage(Color accent) {
    final resolved = ApiConfig.resolveMediaUrl(logoUrl);
    if (resolved == null) {
      return Icon(InstitutionAccent.categoryIcon(category), color: accent);
    }
    return CachedNetworkImage(
      imageUrl: resolved,
      fit: BoxFit.cover,
      errorWidget: (_, __, ___) =>
          Icon(InstitutionAccent.categoryIcon(category), color: accent),
    );
  }
}

class _DeskBadge extends StatelessWidget {
  const _DeskBadge({required this.desk});

  final DeskStatus desk;

  @override
  Widget build(BuildContext context) {
    final colors = context.qmsColors;
    final scheme = Theme.of(context).colorScheme;
    final (label, background, foreground) = switch (desk) {
      DeskStatus.open => ('مفتوح', colors.success, colors.onSuccess),
      DeskStatus.closed => ('مغلق', colors.warning, colors.onWarning),
      DeskStatus.suspended => ('موقوف', scheme.error, scheme.onError),
    };
    return StatusBadge(
      label: label,
      background: background,
      foreground: foreground,
    );
  }
}
