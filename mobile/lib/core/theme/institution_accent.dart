import 'package:flutter/material.dart';

import '../theme/app_colors.dart';

/// لون تمييز خفيف لكل تصنيف مؤسسة — يبقى ضمن نظام الألوان العام.
abstract final class InstitutionAccent {
  static const List<({String hex, String label})> basicColors = [
    (hex: '#0F4C5C', label: 'بترولي'),
    (hex: '#1B4F8A', label: 'أزرق'),
    (hex: '#1B7F3A', label: 'أخضر'),
    (hex: '#9B3D4A', label: 'أحمر'),
    (hex: '#F2A541', label: 'ذهبي'),
    (hex: '#6B3FA0', label: 'بنفسجي'),
    (hex: '#0E7490', label: 'تركوازي'),
    (hex: '#6B4F3A', label: 'بني'),
  ];

  static Color? tryParse(String? hex) {
    if (hex == null || hex.length != 7 || !hex.startsWith('#')) return null;
    final parsed = int.tryParse(hex.substring(1), radix: 16);
    if (parsed == null) return null;
    return Color(0xFF000000 | parsed);
  }

  static Color forCategory(String category) {
    return switch (category) {
      'municipality' => const Color(0xFF4A6741),
      'bank' => const Color(0xFF2E4A6B),
      'hospital' => const Color(0xFF7A4A52),
      'telecom' => const Color(0xFF3D5C7C),
      _ => AppColors.indigoLoom,
    };
  }

  static String categoryLabel(String category) {
    return switch (category) {
      'municipality' => 'بلدية',
      'bank' => 'بنك',
      'hospital' => 'مستشفى',
      'telecom' => 'اتصالات',
      'government' => 'حكومي',
      _ => 'خدمات',
    };
  }

  static IconData categoryIcon(String category) {
    return switch (category) {
      'municipality' => Icons.location_city_outlined,
      'bank' => Icons.account_balance_outlined,
      'hospital' => Icons.local_hospital_outlined,
      'telecom' => Icons.cell_tower_outlined,
      _ => Icons.account_balance_outlined,
    };
  }
}
