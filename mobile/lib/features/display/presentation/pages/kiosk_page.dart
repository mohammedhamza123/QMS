import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../institutions/domain/entities/institution.dart';
import '../../../institutions/domain/usecases/get_institutions.dart';
import '../../../institutions/presentation/bloc/service_type_cubit.dart';

/// شاشة الكiosk — لمس واحد، خطوة واحدة، زر واحد واضح.
class KioskPage extends StatelessWidget {
  const KioskPage({super.key, required this.institutionId});

  final int institutionId;

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: BlocProvider(
        create: (_) =>
            ServiceTypeCubit(sl<GetServiceTypes>())..load(institutionId),
        child: Scaffold(
          backgroundColor: AppColors.stoneMist,
          body: SafeArea(
            child: BlocBuilder<ServiceTypeCubit, ServiceTypeState>(
              builder: (context, state) {
                if (state is ServiceTypeLoading) {
                  return const Center(child: CircularProgressIndicator());
                }
                if (state is ServiceTypeFailure) {
                  return Center(child: Text(state.message));
                }
                if (state is ServiceTypeLoaded) {
                  return _KioskBody(services: state.serviceTypes);
                }
                return const SizedBox.shrink();
              },
            ),
          ),
        ),
      ),
    );
  }
}

class _KioskBody extends StatefulWidget {
  const _KioskBody({required this.services});

  final List<ServiceType> services;

  @override
  State<_KioskBody> createState() => _KioskBodyState();
}

class _KioskBodyState extends State<_KioskBody> {
  ServiceType? _selectedService;

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;

    return Padding(
      padding: const EdgeInsets.all(AppSpacing.lg),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            'خذ دوراً',
            style: textTheme.displaySmall,
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: AppSpacing.sm),
          Text(
            'اختر الخدمة ثم اضغط للانضمام',
            style: textTheme.bodyLarge?.copyWith(color: AppColors.slateMuted),
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: AppSpacing.xl),
          Expanded(
            child: GridView.builder(
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: MediaQuery.sizeOf(context).width > 600 ? 3 : 2,
                crossAxisSpacing: AppSpacing.md,
                mainAxisSpacing: AppSpacing.md,
                childAspectRatio: 1.4,
              ),
              itemCount: widget.services.length,
              itemBuilder: (context, index) {
                final service = widget.services[index];
                final isSelected = _selectedService?.id == service.id;
                return Material(
                  color: isSelected
                      ? AppColors.indigoLoom
                      : AppColors.parchment,
                  child: InkWell(
                    onTap: () => setState(() => _selectedService = service),
                    child: Container(
                      padding: const EdgeInsets.all(AppSpacing.md),
                      decoration: BoxDecoration(
                        border: Border.all(
                          color: isSelected
                              ? AppColors.indigoLoom
                              : AppColors.divider,
                          width: isSelected ? 2 : 1,
                        ),
                      ),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            service.name,
                            style: textTheme.titleMedium?.copyWith(
                              color: isSelected
                                  ? Colors.white
                                  : AppColors.deepMeridian,
                            ),
                            textAlign: TextAlign.center,
                          ),
                          const SizedBox(height: AppSpacing.sm),
                          Text(
                            '${service.estimatedWaitMinutes} د',
                            style: textTheme.bodySmall?.copyWith(
                              color: isSelected
                                  ? Colors.white70
                                  : AppColors.slateMuted,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
          const SizedBox(height: AppSpacing.lg),
          FilledButton(
            onPressed: _selectedService == null
                ? null
                : () => context.push('/queue/join', extra: _selectedService),
            style: FilledButton.styleFrom(
              minimumSize: const Size.fromHeight(72),
              textStyle: textTheme.headlineMedium?.copyWith(
                color: Colors.white,
              ),
            ),
            child: const Text('انضم للطابور'),
          ),
        ],
      ),
    );
  }
}
