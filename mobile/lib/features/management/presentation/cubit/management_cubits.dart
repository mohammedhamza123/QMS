import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/management_remote_datasource.dart';

class InstitutionsAdminCubit extends Cubit<InstitutionsAdminState> {
  InstitutionsAdminCubit(this._remote)
    : super(const InstitutionsAdminInitial());

  final ManagementRemoteDataSource _remote;

  Future<void> load({String? search}) async {
    emit(const InstitutionsAdminLoading());
    try {
      final items = await _remote.getInstitutions(search: search);
      emit(InstitutionsAdminLoaded(items));
    } on ServerException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
    } on NetworkException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
    }
  }

  Future<String?> uploadLogo(String filePath, String fileName) async {
    try {
      return await _remote.uploadInstitutionLogo(filePath, fileName);
    } on ServerException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return null;
    } on NetworkException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return null;
    }
  }

  Future<Map<String, dynamic>?> create(Map<String, dynamic> payload) async {
    try {
      return await _remote.createInstitution(payload);
    } on ServerException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return null;
    } on NetworkException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return null;
    }
  }

  Future<bool> update(int id, Map<String, dynamic> payload) async {
    emit(const InstitutionsAdminLoading());
    try {
      await _remote.updateInstitution(id, payload);
      await load();
      return true;
    } on ServerException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return false;
    }
  }

  Future<bool> delete(int id) async {
    emit(const InstitutionsAdminLoading());
    try {
      await _remote.deleteInstitution(id);
      await load();
      return true;
    } on ServerException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(InstitutionsAdminFailure(error.message));
      return false;
    }
  }
}

abstract class InstitutionsAdminState extends Equatable {
  const InstitutionsAdminState();
  @override
  List<Object?> get props => [];
}

class InstitutionsAdminInitial extends InstitutionsAdminState {
  const InstitutionsAdminInitial();
}

class InstitutionsAdminLoading extends InstitutionsAdminState {
  const InstitutionsAdminLoading();
}

class InstitutionsAdminLoaded extends InstitutionsAdminState {
  const InstitutionsAdminLoaded(this.institutions);
  final List<Map<String, dynamic>> institutions;
  @override
  List<Object?> get props => [institutions];
}

class InstitutionsAdminFailure extends InstitutionsAdminState {
  const InstitutionsAdminFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class MembersAdminCubit extends Cubit<MembersAdminState> {
  MembersAdminCubit(this._remote) : super(const MembersAdminInitial());

  final ManagementRemoteDataSource _remote;

  Future<void> load(int institutionId) async {
    emit(const MembersAdminLoading());
    try {
      final items = await _remote.getMembers(institutionId);
      emit(MembersAdminLoaded(items));
    } on ServerException catch (error) {
      emit(MembersAdminFailure(error.message));
    } on NetworkException catch (error) {
      emit(MembersAdminFailure(error.message));
    }
  }

  Future<bool> create(int institutionId, Map<String, dynamic> payload) async {
    emit(const MembersAdminLoading());
    try {
      await _remote.createMember(institutionId, payload);
      await load(institutionId);
      return true;
    } on ServerException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    }
  }

  Future<bool> update(
    int institutionId,
    int memberId,
    Map<String, dynamic> payload,
  ) async {
    emit(const MembersAdminLoading());
    try {
      await _remote.updateMember(institutionId, memberId, payload);
      await load(institutionId);
      return true;
    } on ServerException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    }
  }

  Future<bool> delete(int institutionId, int memberId) async {
    emit(const MembersAdminLoading());
    try {
      await _remote.deleteMember(institutionId, memberId);
      await load(institutionId);
      return true;
    } on ServerException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(MembersAdminFailure(error.message));
      return false;
    }
  }

  Future<({List<Map<String, dynamic>> services, List<int> selected})?>
  loadAssignments(int institutionId, int memberId) async {
    try {
      final services = await _remote.getServiceTypes(institutionId);
      final selected = await _remote.getAssignments(institutionId, memberId);
      return (services: services, selected: selected);
    } on ServerException {
      return null;
    } on NetworkException {
      return null;
    }
  }

  Future<bool> saveAssignments(
    int institutionId,
    int memberId,
    List<int> serviceTypeIds,
  ) async {
    try {
      await _remote.replaceAssignments(institutionId, memberId, serviceTypeIds);
      return true;
    } on ServerException {
      return false;
    } on NetworkException {
      return false;
    }
  }
}

abstract class MembersAdminState extends Equatable {
  const MembersAdminState();
  @override
  List<Object?> get props => [];
}

class MembersAdminInitial extends MembersAdminState {
  const MembersAdminInitial();
}

class MembersAdminLoading extends MembersAdminState {
  const MembersAdminLoading();
}

class MembersAdminLoaded extends MembersAdminState {
  const MembersAdminLoaded(this.members);
  final List<Map<String, dynamic>> members;
  @override
  List<Object?> get props => [members];
}

class MembersAdminFailure extends MembersAdminState {
  const MembersAdminFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class ServicesAdminCubit extends Cubit<ServicesAdminState> {
  ServicesAdminCubit(this._remote) : super(const ServicesAdminInitial());

  final ManagementRemoteDataSource _remote;

  Future<bool> create(int institutionId, Map<String, dynamic> payload) async {
    emit(const ServicesAdminLoading());
    try {
      await _remote.createServiceType(institutionId, payload);
      emit(const ServicesAdminSuccess('تمت إضافة الخدمة'));
      return true;
    } on ServerException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    }
  }

  Future<bool> update(
    int institutionId,
    int serviceTypeId,
    Map<String, dynamic> payload,
  ) async {
    emit(const ServicesAdminLoading());
    try {
      await _remote.updateServiceType(institutionId, serviceTypeId, payload);
      emit(const ServicesAdminSuccess('تم تحديث الخدمة'));
      return true;
    } on ServerException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    }
  }

  Future<bool> delete(int institutionId, int serviceTypeId) async {
    emit(const ServicesAdminLoading());
    try {
      await _remote.deleteServiceType(institutionId, serviceTypeId);
      emit(const ServicesAdminSuccess('تم حذف الخدمة'));
      return true;
    } on ServerException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    } on NetworkException catch (error) {
      emit(ServicesAdminFailure(error.message));
      return false;
    }
  }
}

abstract class ServicesAdminState extends Equatable {
  const ServicesAdminState();
  @override
  List<Object?> get props => [];
}

class ServicesAdminInitial extends ServicesAdminState {
  const ServicesAdminInitial();
}

class ServicesAdminLoading extends ServicesAdminState {
  const ServicesAdminLoading();
}

class ServicesAdminSuccess extends ServicesAdminState {
  const ServicesAdminSuccess(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class ServicesAdminFailure extends ServicesAdminState {
  const ServicesAdminFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class SystemMonitorCubit extends Cubit<SystemMonitorState> {
  SystemMonitorCubit(this._remote) : super(const SystemMonitorInitial());

  final ManagementRemoteDataSource _remote;

  Future<void> load() async {
    emit(const SystemMonitorLoading());
    try {
      final data = await _remote.getRealtimeConnections();
      emit(SystemMonitorLoaded(data));
    } on ServerException catch (error) {
      emit(SystemMonitorFailure(error.message));
    } on NetworkException catch (error) {
      emit(SystemMonitorFailure(error.message));
    }
  }
}

abstract class SystemMonitorState extends Equatable {
  const SystemMonitorState();
  @override
  List<Object?> get props => [];
}

class SystemMonitorInitial extends SystemMonitorState {
  const SystemMonitorInitial();
}

class SystemMonitorLoading extends SystemMonitorState {
  const SystemMonitorLoading();
}

class SystemMonitorLoaded extends SystemMonitorState {
  const SystemMonitorLoaded(this.data);
  final Map<String, dynamic> data;
  @override
  List<Object?> get props => [data];
}

class SystemMonitorFailure extends SystemMonitorState {
  const SystemMonitorFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class AnnouncementsAdminCubit extends Cubit<AnnouncementsAdminState> {
  AnnouncementsAdminCubit(this._remote)
    : super(const AnnouncementsAdminInitial());

  final ManagementRemoteDataSource _remote;

  Future<void> load(int institutionId) async {
    emit(const AnnouncementsAdminLoading());
    try {
      final items = await _remote.getAnnouncements(institutionId);
      emit(AnnouncementsAdminLoaded(items));
    } on ServerException catch (error) {
      emit(AnnouncementsAdminFailure(error.message));
    } on NetworkException catch (error) {
      emit(AnnouncementsAdminFailure(error.message));
    }
  }

  Future<String?> create(int institutionId, Map<String, dynamic> payload) {
    return _save(
      () => _remote.createAnnouncement(institutionId, payload),
      institutionId,
    );
  }

  Future<String?> update(
    int institutionId,
    int announcementId,
    Map<String, dynamic> payload,
  ) {
    return _save(
      () => _remote.updateAnnouncement(institutionId, announcementId, payload),
      institutionId,
    );
  }

  Future<String?> delete(int institutionId, int announcementId) {
    return _save(
      () => _remote.deleteAnnouncement(institutionId, announcementId),
      institutionId,
    );
  }

  Future<String?> _save(
    Future<Object?> Function() action,
    int institutionId,
  ) async {
    try {
      await action();
      await load(institutionId);
      return null;
    } on ServerException catch (error) {
      return error.message;
    } on NetworkException catch (error) {
      return error.message;
    }
  }
}

abstract class AnnouncementsAdminState extends Equatable {
  const AnnouncementsAdminState();
  @override
  List<Object?> get props => [];
}

class AnnouncementsAdminInitial extends AnnouncementsAdminState {
  const AnnouncementsAdminInitial();
}

class AnnouncementsAdminLoading extends AnnouncementsAdminState {
  const AnnouncementsAdminLoading();
}

class AnnouncementsAdminLoaded extends AnnouncementsAdminState {
  const AnnouncementsAdminLoaded(this.items);
  final List<Map<String, dynamic>> items;
  @override
  List<Object?> get props => [items];
}

class AnnouncementsAdminFailure extends AnnouncementsAdminState {
  const AnnouncementsAdminFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}

class WorkingHoursCubit extends Cubit<WorkingHoursState> {
  WorkingHoursCubit(this._remote) : super(const WorkingHoursInitial());

  final ManagementRemoteDataSource _remote;

  Future<void> load(int institutionId) async {
    emit(const WorkingHoursLoading());
    try {
      final institution = await _remote.getInstitution(institutionId);
      emit(WorkingHoursLoaded(institution));
    } on ServerException catch (error) {
      emit(WorkingHoursFailure(error.message));
    } on NetworkException catch (error) {
      emit(WorkingHoursFailure(error.message));
    }
  }

  Future<String?> save(int institutionId, Map<String, dynamic> payload) async {
    try {
      final institution = await _remote.updateWorkingHours(
        institutionId,
        payload,
      );
      emit(WorkingHoursLoaded(institution));
      return null;
    } on ServerException catch (error) {
      return error.message;
    } on NetworkException catch (error) {
      return error.message;
    }
  }
}

abstract class WorkingHoursState extends Equatable {
  const WorkingHoursState();
  @override
  List<Object?> get props => [];
}

class WorkingHoursInitial extends WorkingHoursState {
  const WorkingHoursInitial();
}

class WorkingHoursLoading extends WorkingHoursState {
  const WorkingHoursLoading();
}

class WorkingHoursLoaded extends WorkingHoursState {
  const WorkingHoursLoaded(this.institution);
  final Map<String, dynamic> institution;
  @override
  List<Object?> get props => [institution];
}

class WorkingHoursFailure extends WorkingHoursState {
  const WorkingHoursFailure(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
