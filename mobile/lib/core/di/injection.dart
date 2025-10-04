import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'package:get_it/get_it.dart';

import '../../features/auth/data/datasources/auth_remote_datasource.dart';

import '../../features/auth/data/repositories/auth_repository_impl.dart';

import '../../features/auth/domain/repositories/auth_repository.dart';

import '../../features/auth/domain/usecases/get_current_user.dart';

import '../../features/auth/domain/usecases/login.dart';

import '../../features/auth/domain/usecases/logout.dart';

import '../../features/auth/domain/usecases/register.dart';

import '../../features/auth/presentation/bloc/auth_bloc.dart';

import '../../features/institutions/data/datasources/institution_remote_datasource.dart';

import '../../features/institutions/data/repositories/institution_repository_impl.dart';

import '../../features/institutions/domain/repositories/institution_repository.dart';

import '../../features/institutions/domain/usecases/get_institutions.dart';

import '../../features/institutions/presentation/bloc/institution_bloc.dart';

import '../../features/institutions/presentation/bloc/institution_detail_cubit.dart';

import '../../features/management/data/datasources/management_remote_datasource.dart';

import '../../features/management/presentation/cubit/audit_log_cubit.dart';
import '../../features/management/presentation/cubit/management_cubits.dart';

import '../../features/notifications/data/datasources/notifications_remote_datasource.dart';
import '../../features/notifications/data/push_notification_service.dart';

import '../../features/notifications/presentation/cubit/notifications_cubit.dart';

import '../../features/profile/data/datasources/profile_remote_datasource.dart';

import '../../features/profile/presentation/cubit/profile_cubit.dart';

import '../../features/queue/data/datasources/queue_remote_datasource.dart';

import '../../features/queue/data/repositories/queue_repository_impl.dart';

import '../../features/queue/domain/repositories/queue_repository.dart';

import '../../features/queue/domain/usecases/queue_usecases.dart';

import '../../features/queue/presentation/bloc/queue_bloc.dart';

import '../../features/staff/data/datasources/staff_remote_datasource.dart';

import '../../features/staff/presentation/bloc/staff_bloc.dart';

import '../../features/staff/presentation/cubit/staff_waiting_cubit.dart';

import '../network/dio_client.dart';

import '../network/ws_client.dart';

final sl = GetIt.instance;

Future<void> configureDependencies() async {
  sl.registerLazySingleton(() => const FlutterSecureStorage());

  sl.registerLazySingleton(() => DioClient(secureStorage: sl()));

  sl.registerLazySingleton(() => WsClient());

  sl.registerLazySingleton(() => AuthRemoteDataSource(sl()));

  sl.registerLazySingleton<AuthRepository>(
    () => AuthRepositoryImpl(sl(), sl(), sl()),
  );

  sl.registerLazySingleton(() => Login(sl()));

  sl.registerLazySingleton(() => Register(sl()));

  sl.registerLazySingleton(() => GetCurrentUser(sl()));

  sl.registerLazySingleton(() => Logout(sl()));

  sl.registerFactory(
    () => AuthBloc(
      login: sl(),

      register: sl(),

      getCurrentUser: sl(),

      logout: sl(),
    ),
  );

  sl.registerLazySingleton(() => InstitutionRemoteDataSource(sl()));

  sl.registerLazySingleton<InstitutionRepository>(
    () => InstitutionRepositoryImpl(sl()),
  );

  sl.registerLazySingleton(() => GetInstitutions(sl()));

  sl.registerLazySingleton(() => GetInstitutionDirectory(sl()));

  sl.registerLazySingleton(() => GetInstitutionDetail(sl()));

  sl.registerLazySingleton(() => GetServiceTypes(sl()));

  sl.registerFactory(
    () => InstitutionBloc(getInstitutions: sl(), getDirectory: sl()),
  );

  sl.registerFactory(() => InstitutionDetailCubit(sl()));

  sl.registerLazySingleton(() => QueueRemoteDataSource(sl()));

  sl.registerLazySingleton<QueueRepository>(
    () => QueueRepositoryImpl(sl(), sl()),
  );

  sl.registerLazySingleton(() => JoinQueue(sl()));

  sl.registerLazySingleton(() => GetMyTicket(sl()));

  sl.registerLazySingleton(() => CancelTicket(sl()));

  sl.registerFactory(
    () => QueueBloc(joinQueue: sl(), getMyTicket: sl(), cancelTicket: sl()),
  );

  sl.registerLazySingleton(() => StaffRemoteDataSource(sl()));

  sl.registerFactory(() => StaffBloc(sl()));

  sl.registerFactory(() => StaffWaitingCubit(sl()));

  sl.registerLazySingleton(() => ProfileRemoteDataSource(sl()));

  sl.registerFactory(() => ProfileCubit(sl()));

  sl.registerLazySingleton(() => NotificationsRemoteDataSource(sl()));

  sl.registerLazySingleton(
    () => PushNotificationService(remote: sl(), secureStorage: sl()),
  );

  sl.registerFactory(() => NotificationsCubit(sl()));

  sl.registerLazySingleton(() => ManagementRemoteDataSource(sl()));

  sl.registerFactory(() => InstitutionsAdminCubit(sl()));

  sl.registerFactory(() => MembersAdminCubit(sl()));

  sl.registerFactory(() => ServicesAdminCubit(sl()));

  sl.registerFactory(() => AnnouncementsAdminCubit(sl()));

  sl.registerFactory(() => WorkingHoursCubit(sl()));

  sl.registerFactory(() => SystemMonitorCubit(sl()));

  sl.registerFactory(() => AuditLogCubit(sl()));
}
