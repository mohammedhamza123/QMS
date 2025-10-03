import 'package:flutter/material.dart';

import '../../features/auth/domain/entities/user.dart';

class ShellDestination {
  const ShellDestination({
    required this.label,
    required this.location,
    required this.icon,
    required this.selectedIcon,
  });

  final String label;
  final String location;
  final IconData icon;
  final IconData selectedIcon;
}

List<ShellDestination> destinationsFor(User user) {
  if (user.isSystemAdmin) return _systemAdminDestinations;
  if (user.isInstitutionAdmin && user.institutionId != null) {
    return _institutionAdminDestinations(user.institutionId!);
  }
  if (user.isStaff) return _staffDestinations;
  if (user.isCitizen) return _citizenDestinations;
  return _accountDestinations;
}

int selectedDestinationIndex(String location, List<ShellDestination> items) {
  var bestIndex = -1;
  var bestLength = -1;
  for (var index = 0; index < items.length; index++) {
    final destination = items[index].location;
    if (!_locationMatches(location, destination)) continue;
    if (destination.length > bestLength) {
      bestIndex = index;
      bestLength = destination.length;
    }
  }
  return bestIndex;
}

bool _locationMatches(String location, String destination) {
  if (location == destination || location.startsWith('$destination/'))
    return true;
  return destination == '/queue/my-ticket' && location.startsWith('/queue/');
}

const _accountDestinations = [
  ShellDestination(
    label: 'حسابي',
    location: '/profile',
    icon: Icons.person_outline,
    selectedIcon: Icons.person,
  ),
];

const _citizenDestinations = [
  ShellDestination(
    label: 'المؤسسات',
    location: '/institutions',
    icon: Icons.apartment_outlined,
    selectedIcon: Icons.apartment,
  ),
  ShellDestination(
    label: 'دوري',
    location: '/queue/my-ticket',
    icon: Icons.confirmation_number_outlined,
    selectedIcon: Icons.confirmation_number,
  ),
  ShellDestination(
    label: 'الإشعارات',
    location: '/notifications',
    icon: Icons.notifications_outlined,
    selectedIcon: Icons.notifications,
  ),
  ShellDestination(
    label: 'حسابي',
    location: '/profile',
    icon: Icons.person_outline,
    selectedIcon: Icons.person,
  ),
];

const _staffDestinations = [
  ShellDestination(
    label: 'الطوابير',
    location: '/staff',
    icon: Icons.desk_outlined,
    selectedIcon: Icons.desk,
  ),
  ShellDestination(
    label: 'الإشعارات',
    location: '/notifications',
    icon: Icons.notifications_outlined,
    selectedIcon: Icons.notifications,
  ),
  ShellDestination(
    label: 'حسابي',
    location: '/profile',
    icon: Icons.person_outline,
    selectedIcon: Icons.person,
  ),
];

const _systemAdminDestinations = [
  ShellDestination(
    label: 'المؤسسات',
    location: '/admin/institutions',
    icon: Icons.domain_outlined,
    selectedIcon: Icons.domain,
  ),
  ShellDestination(
    label: 'التقارير',
    location: '/admin/system-report',
    icon: Icons.insights_outlined,
    selectedIcon: Icons.insights,
  ),
  ShellDestination(
    label: 'السجل',
    location: '/admin/audit',
    icon: Icons.history_outlined,
    selectedIcon: Icons.history,
  ),
  ShellDestination(
    label: 'المراقبة',
    location: '/admin/monitor',
    icon: Icons.monitor_heart_outlined,
    selectedIcon: Icons.monitor_heart,
  ),
  ShellDestination(
    label: 'حسابي',
    location: '/profile',
    icon: Icons.person_outline,
    selectedIcon: Icons.person,
  ),
];

List<ShellDestination> _institutionAdminDestinations(int institutionId) {
  return [
    ShellDestination(
      label: 'المؤشرات',
      location: '/admin/report/$institutionId',
      icon: Icons.insights_outlined,
      selectedIcon: Icons.insights,
    ),
    ShellDestination(
      label: 'الخدمات',
      location: '/admin/services/$institutionId',
      icon: Icons.miscellaneous_services_outlined,
      selectedIcon: Icons.miscellaneous_services,
    ),
    ShellDestination(
      label: 'الموظفون',
      location: '/admin/members/$institutionId',
      icon: Icons.groups_outlined,
      selectedIcon: Icons.groups,
    ),
    ShellDestination(
      label: 'الإعلانات',
      location: '/admin/announcements/$institutionId',
      icon: Icons.campaign_outlined,
      selectedIcon: Icons.campaign,
    ),
    ShellDestination(
      label: 'الدوام',
      location: '/admin/hours/$institutionId',
      icon: Icons.schedule_outlined,
      selectedIcon: Icons.schedule,
    ),
    ShellDestination(
      label: 'حسابي',
      location: '/profile',
      icon: Icons.person_outline,
      selectedIcon: Icons.person,
    ),
  ];
}
