import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/role_labels.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/qms_page_header.dart';
import '../../../../core/widgets/soft_card.dart';
import '../../../auth/domain/entities/user.dart';
import '../../../auth/presentation/bloc/auth_bloc.dart';
import '../../../auth/presentation/bloc/auth_event.dart';
import '../../../auth/presentation/bloc/auth_state.dart';
import '../../../institutions/presentation/bloc/institution_bloc.dart';

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: BlocBuilder<AuthBloc, AuthState>(
          builder: (context, state) {
            if (state is! AuthAuthenticated) {
              return const Center(child: CircularProgressIndicator());
            }
            return _HomeBody(user: state.user);
          },
        ),
      ),
    );
  }
}

class _HomeBody extends StatelessWidget {
  const _HomeBody({required this.user});

  final User user;

  @override
  Widget build(BuildContext context) {
    return ListView(
      clipBehavior: Clip.none,
      keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
      padding: const EdgeInsets.fromLTRB(
        AppSpacing.lg,
        AppSpacing.md,
        AppSpacing.lg,
        AppSpacing.xxl,
      ),
      children: [
        QmsPageHeader(
          title: 'مرحباً، ${user.fullName}',
          subtitle: roleLabel(user.role),
          trailing: IconButton(
            icon: const Icon(Icons.logout),
            tooltip: 'خروج',
            onPressed: () =>
                context.read<AuthBloc>().add(const AuthLogoutRequested()),
          ),
        ),
        const SizedBox(height: AppSpacing.md),
        _SectionTitle(title: 'حسابي'),
        _HomeActionTile(
          title: 'الملف الشخصي',
          subtitle: 'تعديل البيانات وكلمة المرور',
          icon: Icons.person_outline,
          onTap: () => context.push('/profile'),
        ),
        const SizedBox(height: AppSpacing.sm),
        _HomeActionTile(
          title: 'الإشعارات',
          subtitle: 'سجل الإشعارات وتسجيل الجهاز',
          icon: Icons.notifications_outlined,
          onTap: () => context.push('/notifications'),
        ),
        if (user.isCitizen) ...[
          const SizedBox(height: AppSpacing.lg),
          _SectionTitle(title: 'المواطن'),
          _HomeActionTile(
            title: 'دليل المؤسسات',
            subtitle: 'تصفّح المؤسسات وحالة الطابور',
            icon: Icons.apartment_outlined,
            onTap: () {
              context.read<InstitutionBloc>().add(
                const DirectoryLoadRequested(),
              );
              context.push('/institutions');
            },
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'دوري الحالي',
            subtitle: 'تابع ترتيبك والوقت المتوقع',
            icon: Icons.confirmation_number_outlined,
            onTap: () => context.push('/queue/my-ticket'),
          ),
        ],
        if (user.isStaff || user.isInstitutionAdmin) ...[
          const SizedBox(height: AppSpacing.lg),
          _SectionTitle(title: 'الموظف'),
          _HomeActionTile(
            title: 'وحدة الموظف',
            subtitle: 'استدعاء، إنهاء، تخطي، قائمة الانتظار',
            icon: Icons.desk_outlined,
            onTap: () => context.push('/staff'),
          ),
        ],
        if (user.isInstitutionAdmin && user.institutionId != null) ...[
          const SizedBox(height: AppSpacing.lg),
          _SectionTitle(title: 'إدارة المؤسسة'),
          _HomeActionTile(
            title: 'إدارة الخدمات',
            subtitle: 'إضافة وتعديل أنواع الخدمات',
            icon: Icons.miscellaneous_services_outlined,
            onTap: () => context.push('/admin/services/${user.institutionId}'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'إدارة الموظفين',
            subtitle: 'إضافة وتعديل حسابات الموظفين',
            icon: Icons.groups_outlined,
            onTap: () => context.push('/admin/members/${user.institutionId}'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'وقت العمل',
            subtitle: 'تحديد ساعات فتح المؤسسة وإغلاقها',
            icon: Icons.schedule_outlined,
            onTap: () => context.push('/admin/hours/${user.institutionId}'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'تقرير الأداء',
            subtitle: 'إحصائيات مؤسستك اليوم',
            icon: Icons.bar_chart_outlined,
            onTap: () => context.push('/admin/report/${user.institutionId}'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'شاشة الاستقبال',
            subtitle: 'واجهة أخذ دور للمواطنين داخل المؤسسة',
            icon: Icons.touch_app_outlined,
            onTap: () => context.push('/kiosk/${user.institutionId}'),
          ),
        ],
        if (user.isSystemAdmin) ...[
          const SizedBox(height: AppSpacing.lg),
          _SectionTitle(title: 'الإدارة المركزية'),
          _HomeActionTile(
            title: 'إدارة المؤسسات',
            subtitle: 'إنشاء وتعديل وحذف المؤسسات',
            icon: Icons.domain_outlined,
            onTap: () => context.push('/admin/institutions'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'لوحة الإدارة المركزية',
            subtitle: 'تقرير أداء النظام',
            icon: Icons.dashboard_outlined,
            onTap: () => context.push('/admin/system-report'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'مراقبة الاتصالات',
            subtitle: 'اتصالات WebSocket النشطة',
            icon: Icons.monitor_heart_outlined,
            onTap: () => context.push('/admin/monitor'),
          ),
          const SizedBox(height: AppSpacing.sm),
          _HomeActionTile(
            title: 'دليل المؤسسات',
            subtitle: 'استعراض كل المؤسسات',
            icon: Icons.list_alt_outlined,
            onTap: () {
              context.read<InstitutionBloc>().add(
                const DirectoryLoadRequested(),
              );
              context.push('/institutions');
            },
          ),
        ],
      ],
    );
  }
}

class _SectionTitle extends StatelessWidget {
  const _SectionTitle({required this.title});

  static const double _markWidth = 3;
  static const double _markHeight = 14;

  final String title;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.only(bottom: AppSpacing.sm, top: AppSpacing.xs),
      child: Row(
        children: [
          Container(
            width: _markWidth,
            height: _markHeight,
            decoration: BoxDecoration(
              color: scheme.primary,
              borderRadius: BorderRadius.circular(AppRadius.sm),
            ),
          ),
          const SizedBox(width: AppSpacing.sm),
          Text(title, style: Theme.of(context).textTheme.titleSmall),
        ],
      ),
    );
  }
}

class _HomeActionTile extends StatelessWidget {
  const _HomeActionTile({
    required this.title,
    required this.subtitle,
    required this.icon,
    required this.onTap,
  });

  final String title;
  final String subtitle;
  final IconData icon;
  final VoidCallback onTap;

  static const double _iconExtent = 44;
  static const double _iconSize = 22;
  static const double _wash = 0.1;
  static const double _chevronSize = 16;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return SoftCard(
      onTap: onTap,
      child: Row(
        children: [
          DecoratedBox(
            decoration: BoxDecoration(
              color: scheme.primary.withValues(alpha: _wash),
              borderRadius: BorderRadius.circular(AppRadius.md),
            ),
            child: SizedBox(
              width: _iconExtent,
              height: _iconExtent,
              child: Icon(icon, color: scheme.primary, size: _iconSize),
            ),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title, style: Theme.of(context).textTheme.titleMedium),
                const SizedBox(height: AppSpacing.xs),
                Text(subtitle, style: Theme.of(context).textTheme.bodySmall),
              ],
            ),
          ),
          Icon(
            Icons.chevron_left,
            color: scheme.onSurfaceVariant,
            size: _chevronSize,
          ),
        ],
      ),
    );
  }
}
