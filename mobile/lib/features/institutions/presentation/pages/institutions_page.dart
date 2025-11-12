import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_text_field.dart';
import '../../../../core/widgets/empty_state.dart';
import '../../../../core/widgets/entrance.dart';
import '../../../../core/widgets/error_state.dart';
import '../../../../core/widgets/institution_announcements.dart';
import '../../../../core/widgets/org_card.dart';
import '../../../../core/widgets/qms_page_header.dart';
import '../../../../core/widgets/skeleton_loader.dart';
import '../bloc/institution_bloc.dart';

class InstitutionsPage extends StatefulWidget {
  const InstitutionsPage({super.key});

  @override
  State<InstitutionsPage> createState() => _InstitutionsPageState();
}

class _InstitutionsPageState extends State<InstitutionsPage> {
  final _searchController = TextEditingController();

  static const _categories = [
    (null, 'الكل'),
    ('government', 'حكومي'),
    ('municipality', 'بلدية'),
    ('bank', 'بنك'),
    ('hospital', 'مستشفى'),
    ('telecom', 'اتصالات'),
  ];

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Scaffold(
        body: SafeArea(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              QmsPageHeader(
                title: 'دليل المؤسسات',
                subtitle: 'اختر مؤسسة واطّلع على حالة الطابور قبل الانضمام',
              ),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
                child: AppTextField(
                  controller: _searchController,
                  label: 'بحث',
                  hint: 'ابحث باسم المؤسسة...',
                  textInputAction: TextInputAction.search,
                  prefixIcon: const Icon(Icons.search),
                  onSubmitted: (value) => context.read<InstitutionBloc>().add(
                    DirectorySearchChanged(value.trim()),
                  ),
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
              SizedBox(
                height: AppSpacing.touchTarget,
                child: BlocBuilder<InstitutionBloc, InstitutionState>(
                  buildWhen: (previous, current) => current is DirectoryLoaded,
                  builder: (context, state) {
                    final selectedCategory = state is DirectoryLoaded
                        ? state.category
                        : null;
                    return ListView.separated(
                      scrollDirection: Axis.horizontal,
                      padding: const EdgeInsets.symmetric(
                        horizontal: AppSpacing.md,
                      ),
                      itemCount: _categories.length,
                      separatorBuilder: (_, __) =>
                          const SizedBox(width: AppSpacing.sm),
                      itemBuilder: (context, index) {
                        final (value, label) = _categories[index];
                        final isSelected = selectedCategory == value;
                        return FilterChip(
                          label: Text(label),
                          selected: isSelected,
                          onSelected: (_) => context
                              .read<InstitutionBloc>()
                              .add(DirectoryCategoryChanged(value)),
                        );
                      },
                    );
                  },
                ),
              ),
              const SizedBox(height: AppSpacing.sm),
              Expanded(
                child: BlocBuilder<InstitutionBloc, InstitutionState>(
                  builder: (context, state) {
                    if (state is InstitutionLoading ||
                        state is InstitutionInitial) {
                      return const SkeletonLoader();
                    }
                    if (state is InstitutionFailure) {
                      return ErrorState(
                        message: state.message,
                        onRetry: () => context.read<InstitutionBloc>().add(
                          DirectoryLoadRequested(
                            search: _searchController.text.trim(),
                          ),
                        ),
                      );
                    }
                    if (state is DirectoryLoaded) {
                      if (state.institutions.isEmpty) {
                        return const EmptyState(
                          title: 'لا توجد مؤسسات مطابقة',
                          message: 'جرّب اسماً أو تصنيفاً آخر',
                          icon: Icons.apartment_outlined,
                        );
                      }
                      return ListView.separated(
                        clipBehavior: Clip.none,
                        padding: const EdgeInsets.all(AppSpacing.md),
                        itemCount: state.institutions.length,
                        separatorBuilder: (_, __) =>
                            const SizedBox(height: AppSpacing.md),
                        itemBuilder: (context, index) {
                          final institution = state.institutions[index];
                          return Entrance(
                            key: ValueKey<int>(institution.id),
                            index: index,
                            child: OrgCard(
                              name: institution.name,
                              category: institution.category,
                              isActive: institution.isActive,
                              opensAt: institution.opensAt,
                              closesAt: institution.closesAt,
                              address: institution.address,
                              logoUrl: institution.logoUrl,
                              accentColor: institution.accentColor,
                              announcements: [
                                for (final item in institution.announcements)
                                  OrgAnnouncement(
                                    title: item.title,
                                    body: item.body,
                                    kind: item.kind,
                                    isPinned: item.isPinned,
                                  ),
                              ],
                              onOpen: () => context.push(
                                '/institutions/${institution.id}',
                              ),
                            ),
                          );
                        },
                      );
                    }
                    return const SizedBox.shrink();
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
