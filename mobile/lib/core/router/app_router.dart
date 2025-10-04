import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../features/admin/presentation/pages/admin_pages.dart';
import '../../features/auth/presentation/bloc/auth_bloc.dart';
import '../../features/auth/presentation/bloc/auth_event.dart';
import '../../features/auth/presentation/bloc/auth_state.dart';
import '../../features/auth/presentation/pages/login_page.dart';
import '../../features/auth/presentation/pages/register_page.dart';
import '../../features/display/presentation/pages/kiosk_page.dart';
import '../../features/display/presentation/pages/public_display_route.dart';
import '../../features/home/presentation/pages/home_page.dart';
import '../../features/institutions/domain/entities/institution.dart';
import '../../features/institutions/presentation/bloc/institution_bloc.dart';
import '../../features/institutions/presentation/pages/institution_detail_page.dart';
import '../../features/institutions/presentation/pages/institutions_page.dart';
import '../../features/management/presentation/pages/announcements_admin_page.dart';
import '../../features/management/presentation/pages/audit_log_page.dart';
import '../../features/management/presentation/pages/institutions_admin_page.dart';
import '../../features/management/presentation/pages/members_admin_page.dart';
import '../../features/management/presentation/pages/services_admin_page.dart';
import '../../features/management/presentation/pages/working_hours_page.dart';
import '../../features/notifications/data/push_notification_service.dart';
import '../../features/notifications/presentation/pages/notifications_page.dart';
import '../../features/profile/presentation/pages/profile_page.dart';
import '../../features/queue/presentation/bloc/queue_bloc.dart';
import '../../features/queue/presentation/pages/ticket_page.dart';
import '../../features/staff/presentation/pages/staff_page.dart';
import '../../features/staff/presentation/pages/staff_services_page.dart';
import '../di/injection.dart';
import '../shell/role_shell.dart';
import 'role_access.dart';

class AppRouter {
  static GoRouter create() {
    final authBloc = sl<AuthBloc>()..add(const AuthStarted());
    authBloc.stream.listen((state) {
      if (state is AuthAuthenticated) {
        unawaited(sl<PushNotificationService>().syncToken());
      }
    });

    return GoRouter(
      initialLocation: RoleAccess.login,
      refreshListenable: _AuthRefreshListenable(authBloc),
      redirect: (context, state) =>
          _redirect(authBloc.state, state.matchedLocation),
      routes: [
        GoRoute(
          path: RoleAccess.login,
          builder: (_, __) =>
              BlocProvider.value(value: authBloc, child: const LoginPage()),
        ),
        GoRoute(
          path: RoleAccess.register,
          builder: (_, __) =>
              BlocProvider.value(value: authBloc, child: const RegisterPage()),
        ),
        GoRoute(
          path: '/kiosk/:institutionId',
          builder: (_, state) {
            final institutionId = int.parse(
              state.pathParameters['institutionId']!,
            );
            return KioskPage(institutionId: institutionId);
          },
        ),
        GoRoute(
          path: '/display/:serviceTypeId',
          builder: (_, state) {
            final serviceTypeId = int.parse(
              state.pathParameters['serviceTypeId']!,
            );
            final extra = state.extra as Map<String, String>?;
            return PublicDisplayRoute(
              serviceTypeId: serviceTypeId,
              serviceName: extra?['serviceName'],
              institutionName: extra?['institutionName'],
            );
          },
        ),
        ShellRoute(
          builder: (context, state, child) {
            return BlocProvider.value(
              value: authBloc,
              child: RoleShell(location: state.matchedLocation, child: child),
            );
          },
          routes: [
            GoRoute(
              path: '/home',
              builder: (_, __) => MultiBlocProvider(
                providers: [
                  BlocProvider.value(value: authBloc),
                  BlocProvider(create: (_) => sl<InstitutionBloc>()),
                ],
                child: const HomePage(),
              ),
            ),
            GoRoute(
              path: '/profile',
              builder: (_, __) => const ProfilePageRoute(),
            ),
            GoRoute(
              path: '/notifications',
              builder: (_, __) => const NotificationsPage(),
            ),
            GoRoute(
              path: '/institutions',
              builder: (_, __) => BlocProvider(
                create: (_) =>
                    sl<InstitutionBloc>()..add(const DirectoryLoadRequested()),
                child: const InstitutionsPage(),
              ),
            ),
            GoRoute(
              path: '/institutions/:id',
              builder: (context, state) {
                final institutionId = int.parse(state.pathParameters['id']!);
                return InstitutionDetailPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/queue/join',
              builder: (_, state) => BlocProvider(
                create: (_) => sl<QueueBloc>(),
                child: TicketPage(serviceType: state.extra as ServiceType?),
              ),
            ),
            GoRoute(
              path: '/queue/my-ticket',
              builder: (_, __) => BlocProvider(
                create: (_) => sl<QueueBloc>(),
                child: const TicketPage(loadExisting: true),
              ),
            ),
            GoRoute(
              path: '/staff',
              builder: (_, __) => _staffServices(authBloc),
            ),
            GoRoute(
              path: '/staff/console/:serviceTypeId',
              builder: (_, state) {
                final serviceTypeId = int.parse(
                  state.pathParameters['serviceTypeId']!,
                );
                final serviceName = state.extra as String? ?? 'الخدمة';
                return StaffPage(
                  serviceTypeId: serviceTypeId,
                  serviceName: serviceName,
                );
              },
            ),
            GoRoute(
              path: '/admin/institutions',
              builder: (_, __) => const InstitutionsAdminPage(),
            ),
            GoRoute(
              path: '/admin/audit',
              builder: (_, __) => const AuditLogPage(),
            ),
            GoRoute(
              path: '/admin/institutions/new',
              builder: (_, __) => const InstitutionFormPage(),
            ),
            GoRoute(
              path: '/admin/institutions/:id/edit',
              builder: (_, state) {
                final institution = state.extra as Map<String, dynamic>;
                return InstitutionFormPage(institution: institution);
              },
            ),
            GoRoute(
              path: '/admin/members/:institutionId',
              builder: (_, state) {
                final institutionId = int.parse(
                  state.pathParameters['institutionId']!,
                );
                return MembersAdminPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/admin/announcements/:institutionId',
              builder: (_, state) {
                final institutionId = int.parse(
                  state.pathParameters['institutionId']!,
                );
                return AnnouncementsAdminPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/admin/hours/:institutionId',
              builder: (_, state) {
                final institutionId = int.parse(
                  state.pathParameters['institutionId']!,
                );
                return WorkingHoursPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/admin/services/:institutionId',
              builder: (_, state) {
                final institutionId = int.parse(
                  state.pathParameters['institutionId']!,
                );
                return ServicesAdminPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/admin/monitor',
              builder: (_, __) => const SystemMonitorPage(),
            ),
            GoRoute(
              path: '/admin/report/:id',
              builder: (_, state) {
                final institutionId = int.parse(state.pathParameters['id']!);
                return AdminReportPage(institutionId: institutionId);
              },
            ),
            GoRoute(
              path: '/admin/system-report',
              builder: (_, __) => const SystemReportPage(),
            ),
          ],
        ),
      ],
    );
  }

  static String? _redirect(AuthState authState, String location) {
    final isAuthRoute =
        location == RoleAccess.login || location == RoleAccess.register;
    if (authState is AuthInitial || authState is AuthLoading) return null;
    if (authState is! AuthAuthenticated) {
      return isAuthRoute ? null : RoleAccess.login;
    }
    if (isAuthRoute || !RoleAccess.canAccess(authState.user, location)) {
      return RoleAccess.homeLocation(authState.user);
    }
    return null;
  }
}

Widget _staffServices(AuthBloc authBloc) {
  final authState = authBloc.state;
  if (authState is! AuthAuthenticated || authState.user.institutionId == null) {
    return const Scaffold(body: Center(child: CircularProgressIndicator()));
  }
  return StaffServicesPage(institutionId: authState.user.institutionId!);
}

class _AuthRefreshListenable extends ChangeNotifier {
  _AuthRefreshListenable(this._authBloc) {
    _subscription = _authBloc.stream.listen((_) => notifyListeners());
  }

  final AuthBloc _authBloc;
  late final dynamic _subscription;

  @override
  void dispose() {
    _subscription.cancel();
    super.dispose();
  }
}
