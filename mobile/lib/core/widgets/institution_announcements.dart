import 'package:flutter/material.dart';

import '../theme/app_spacing.dart';
import '../theme/qms_colors.dart';

class OrgAnnouncement {
  const OrgAnnouncement({
    required this.title,
    required this.body,
    required this.kind,
    this.isPinned = false,
  });

  final String title;
  final String body;
  final String kind;
  final bool isPinned;
}

class InstitutionAnnouncementsSection extends StatelessWidget {
  const InstitutionAnnouncementsSection({
    super.key,
    required this.announcements,
    this.accent,
    this.maxBodyLines = _compactBodyLines,
  });

  static const int _compactBodyLines = 3;
  static const double _headingIconSize = 18;

  final List<OrgAnnouncement> announcements;
  final Color? accent;
  final int? maxBodyLines;

  @override
  Widget build(BuildContext context) {
    if (announcements.isEmpty) return const SizedBox.shrink();
    final scheme = Theme.of(context).colorScheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Icon(
              Icons.campaign_outlined,
              size: _headingIconSize,
              color: accent ?? scheme.primary,
            ),
            const SizedBox(width: AppSpacing.sm),
            Text('الإعلانات', style: Theme.of(context).textTheme.titleSmall),
            const Spacer(),
            Text(
              '${announcements.length}',
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                color: accent ?? scheme.primary,
              ),
            ),
          ],
        ),
        const SizedBox(height: AppSpacing.sm),
        for (var index = 0; index < announcements.length; index++) ...[
          if (index > 0) const SizedBox(height: AppSpacing.sm),
          _AnnouncementCard(
            announcement: announcements[index],
            accent: accent,
            maxBodyLines: maxBodyLines,
          ),
        ],
      ],
    );
  }
}

class _AnnouncementCard extends StatelessWidget {
  const _AnnouncementCard({
    required this.announcement,
    required this.maxBodyLines,
    this.accent,
  });

  static const double _railWidth = 3;

  final OrgAnnouncement announcement;
  final Color? accent;
  final int? maxBodyLines;

  @override
  Widget build(BuildContext context) {
    final visual = _kindVisual(context, announcement.kind, accent);
    return DecoratedBox(
      decoration: BoxDecoration(
        color: visual.color.withValues(alpha: 0.08),
        borderRadius: BorderRadius.circular(AppRadius.md),
        border: BorderDirectional(
          start: BorderSide(color: visual.color, width: _railWidth),
        ),
      ),
      child: Padding(
        padding: const EdgeInsetsDirectional.fromSTEB(
          AppSpacing.sm,
          AppSpacing.sm,
          AppSpacing.md,
          AppSpacing.sm,
        ),
        child: _AnnouncementBody(
          announcement: announcement,
          visual: visual,
          maxBodyLines: maxBodyLines,
        ),
      ),
    );
  }
}

class _AnnouncementBody extends StatelessWidget {
  const _AnnouncementBody({
    required this.announcement,
    required this.visual,
    required this.maxBodyLines,
  });

  static const double _kindIconSize = 16;

  final OrgAnnouncement announcement;
  final _KindVisual visual;
  final int? maxBodyLines;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(visual.icon, size: _kindIconSize, color: visual.color),
            const SizedBox(width: AppSpacing.xs),
            Text(
              visual.label,
              style: text.labelSmall?.copyWith(
                color: visual.color,
                fontWeight: FontWeight.w700,
              ),
            ),
            if (announcement.isPinned) ...[
              const Spacer(),
              Icon(Icons.push_pin, size: _kindIconSize, color: visual.color),
            ],
          ],
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(announcement.title, style: text.titleSmall),
        const SizedBox(height: AppSpacing.xs),
        Text(
          announcement.body,
          maxLines: maxBodyLines,
          overflow: maxBodyLines == null ? null : TextOverflow.ellipsis,
          style: text.bodySmall,
        ),
      ],
    );
  }
}

class _KindVisual {
  const _KindVisual({
    required this.icon,
    required this.label,
    required this.color,
  });

  final IconData icon;
  final String label;
  final Color color;
}

_KindVisual _kindVisual(BuildContext context, String kind, Color? accent) {
  final scheme = Theme.of(context).colorScheme;
  return switch (kind) {
    'offer' => _KindVisual(
      icon: Icons.local_offer_outlined,
      label: 'عرض',
      color: scheme.secondary,
    ),
    'closure' => _KindVisual(
      icon: Icons.event_busy_outlined,
      label: 'إغلاق',
      color: scheme.error,
    ),
    _ => _KindVisual(
      icon: Icons.campaign_outlined,
      label: 'تنبيه',
      color: accent ?? context.qmsColors.accent,
    ),
  };
}
