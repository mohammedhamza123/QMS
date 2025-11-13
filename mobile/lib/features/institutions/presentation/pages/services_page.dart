import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/di/injection.dart';
import '../../domain/usecases/get_institutions.dart';
import '../bloc/service_type_cubit.dart';

class ServicesPage extends StatelessWidget {
  const ServicesPage({
    super.key,
    required this.institutionId,
    required this.institutionName,
  });

  final int institutionId;
  final String institutionName;

  @override
  Widget build(BuildContext context) {
    return Directionality(
      textDirection: TextDirection.rtl,
      child: BlocProvider(
        create: (_) =>
            ServiceTypeCubit(sl<GetServiceTypes>())..load(institutionId),
        child: Scaffold(
          appBar: AppBar(title: Text(institutionName)),
          body: BlocBuilder<ServiceTypeCubit, ServiceTypeState>(
            builder: (context, state) {
              if (state is ServiceTypeLoading) {
                return const Center(child: CircularProgressIndicator());
              }
              if (state is ServiceTypeFailure) {
                return Center(child: Text(state.message));
              }
              if (state is ServiceTypeLoaded) {
                return ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: state.serviceTypes.length,
                  itemBuilder: (context, index) {
                    final service = state.serviceTypes[index];
                    return Card(
                      child: ListTile(
                        title: Text(service.name),
                        subtitle: Text(
                          'منتظرون: ${service.waitingCount} • '
                          'الوقت المتوقع: ${service.estimatedWaitMinutes} د',
                        ),
                        trailing: FilledButton(
                          onPressed: () =>
                              context.push('/queue/join', extra: service),
                          child: const Text('انضم'),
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
      ),
    );
  }
}
