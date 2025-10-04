import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/domain/entities/user.dart';
import '../../features/auth/presentation/bloc/auth_bloc.dart';
import '../../features/auth/presentation/bloc/auth_event.dart';
import '../../features/auth/presentation/bloc/auth_state.dart';
import '../constants/role_labels.dart';
import '../theme/app_breakpoints.dart';
import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';
import 'shell_destinations.dart';

class RoleShell extends StatelessWidget {
  const RoleShell({super.key, required this.location, required this.child});

  final String location;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<AuthBloc, AuthState>(
      builder: (context, state) {
        if (state is! AuthAuthenticated) {
          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        }
        return _RoleScaffold(
          user: state.user,
          location: location,
          child: child,
        );
      },
    );
  }
}

class _RoleScaffold extends StatelessWidget {
  const _RoleScaffold({
    required this.user,
    required this.location,
    required this.child,
  });

  final User user;
  final String location;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final destinations = destinationsFor(user);
    final selectedIndex = selectedDestinationIndex(location, destinations);

    return LayoutBuilder(
      builder: (context, constraints) {
        final useRail = constraints.maxWidth >= AppBreakpoints.navigationRail;
        if (!useRail) {
          return _PhoneShell(
            destinations: destinations,
            selectedIndex: selectedIndex,
            child: child,
          );
        }
        return Scaffold(
          body: Row(
            children: [
              _RoleRail(
                user: user,
                destinations: destinations,
                selectedIndex: selectedIndex,
                extended:
                    constraints.maxWidth >=
                    AppBreakpoints.navigationRailExtended,
              ),
              const VerticalDivider(width: 1),
              Expanded(child: child),
            ],
          ),
        );
      },
    );
  }
}

class _PhoneShell extends StatelessWidget {
  const _PhoneShell({
    required this.destinations,
    required this.selectedIndex,
    required this.child,
  });

  final List<ShellDestination> destinations;
  final int selectedIndex;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final index = selectedIndex < 0 ? 0 : selectedIndex;
    return Scaffold(
      body: child,
      bottomNavigationBar: DecoratedBox(
        decoration: BoxDecoration(
          border: Border(top: BorderSide(color: scheme.outlineVariant)),
        ),
        child: NavigationBar(
          animationDuration: AppMotion.transition,
          selectedIndex: index,
          backgroundColor: scheme.surface,
          surfaceTintColor: Colors.transparent,
          destinations: [
            for (final item in destinations)
              NavigationDestination(
                icon: Icon(item.icon),
                selectedIcon: Icon(item.selectedIcon),
                label: item.label,
              ),
          ],
          onDestinationSelected: (next) =>
              context.go(destinations[next].location),
        ),
      ),
    );
  }
}

class _RoleRail extends StatelessWidget {
  const _RoleRail({
    required this.user,
    required this.destinations,
    required this.selectedIndex,
    required this.extended,
  });

  final User user;
  final List<ShellDestination> destinations;
  final int selectedIndex;
  final bool extended;

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: NavigationRail(
        extended: extended,
        selectedIndex: selectedIndex < 0 ? 0 : selectedIndex,
        labelType: extended
            ? NavigationRailLabelType.none
            : NavigationRailLabelType.all,
        leading: Padding(
          padding: const EdgeInsetsDirectional.only(
            top: AppSpacing.sm,
            start: AppSpacing.sm,
            end: AppSpacing.sm,
          ),
          child: Column(
            children: [
              Text(
                roleLabel(user.role),
                style: Theme.of(context).textTheme.labelMedium,
              ),
              IconButton(
                tooltip: 'خروج',
                onPressed: () =>
                    context.read<AuthBloc>().add(const AuthLogoutRequested()),
                icon: const Icon(Icons.logout),
              ),
            ],
          ),
        ),
        destinations: [
          for (final item in destinations)
            NavigationRailDestination(
              icon: Icon(item.icon),
              selectedIcon: Icon(item.selectedIcon),
              label: Text(item.label),
            ),
        ],
        onDestinationSelected: (index) =>
            context.go(destinations[index].location),
      ),
    );
  }
}
