import 'package:equatable/equatable.dart';

class User extends Equatable {
  const User({
    required this.id,
    required this.fullName,
    required this.phone,
    required this.role,
    required this.isActive,
    this.institutionId,
  });

  final int id;
  final String fullName;
  final String phone;
  final String role;
  final bool isActive;
  final int? institutionId;

  bool get isCitizen => role == 'citizen';
  bool get isStaff => role == 'staff';
  bool get isInstitutionAdmin => role == 'institution_admin';
  bool get isSystemAdmin => role == 'system_admin';

  @override
  List<Object?> get props => [
    id,
    fullName,
    phone,
    role,
    isActive,
    institutionId,
  ];
}
