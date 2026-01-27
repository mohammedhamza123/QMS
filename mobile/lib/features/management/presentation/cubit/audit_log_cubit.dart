import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/error/exceptions.dart';
import '../../data/datasources/management_remote_datasource.dart';

class AuditEntry extends Equatable {
  const AuditEntry({
    required this.id,
    required this.actorName,
    required this.action,
    required this.summary,
    required this.createdAt,
  });

  final int id;
  final String actorName;
  final String action;
  final String summary;
  final DateTime? createdAt;

  factory AuditEntry.fromJson(Map<String, dynamic> json) {
    return AuditEntry(
      id: json['id'] as int,
      actorName: json['actor_name'] as String? ?? '',
      action: json['action'] as String? ?? '',
      summary: json['summary'] as String? ?? '',
      createdAt: DateTime.tryParse(
        json['created_at'] as String? ?? '',
      )?.toLocal(),
    );
  }

  @override
  List<Object?> get props => [id, actorName, action, summary, createdAt];
}

class AuditLogCubit extends Cubit<AuditLogState> {
  AuditLogCubit(this._remote) : super(const AuditLogInitial());

  static const int pageSize = 20;

  final ManagementRemoteDataSource _remote;

  Future<void> load() async {
    emit(const AuditLogLoading());
    try {
      final page = await _fetch(1);
      emit(page);
    } on ServerException catch (error) {
      emit(AuditLogFailure(error.message));
    } on NetworkException catch (error) {
      emit(AuditLogFailure(error.message));
    }
  }

  Future<void> loadMore() async {
    final current = state;
    if (current is! AuditLogLoaded ||
        current.page >= current.pages ||
        current.isLoadingMore) {
      return;
    }
    emit(current.copyWith(isLoadingMore: true));
    try {
      final next = await _fetch(current.page + 1);
      emit(next.copyWith(entries: [...current.entries, ...next.entries]));
    } on ServerException catch (error) {
      emit(AuditLogFailure(error.message));
    } on NetworkException catch (error) {
      emit(AuditLogFailure(error.message));
    }
  }

  Future<AuditLogLoaded> _fetch(int page) async {
    final data = await _remote.getAuditLogs(page: page, pageSize: pageSize);
    final items = data['items'] as List<dynamic>? ?? [];
    return AuditLogLoaded(
      entries: [
        for (final item in items)
          AuditEntry.fromJson(item as Map<String, dynamic>),
      ],
      page: data['page'] as int? ?? page,
      pages: data['pages'] as int? ?? 1,
    );
  }
}

abstract class AuditLogState extends Equatable {
  const AuditLogState();

  @override
  List<Object?> get props => [];
}

class AuditLogInitial extends AuditLogState {
  const AuditLogInitial();
}

class AuditLogLoading extends AuditLogState {
  const AuditLogLoading();
}

class AuditLogLoaded extends AuditLogState {
  const AuditLogLoaded({
    required this.entries,
    required this.page,
    required this.pages,
    this.isLoadingMore = false,
  });

  final List<AuditEntry> entries;
  final int page;
  final int pages;
  final bool isLoadingMore;

  AuditLogLoaded copyWith({
    List<AuditEntry>? entries,
    int? page,
    int? pages,
    bool? isLoadingMore,
  }) {
    return AuditLogLoaded(
      entries: entries ?? this.entries,
      page: page ?? this.page,
      pages: pages ?? this.pages,
      isLoadingMore: isLoadingMore ?? this.isLoadingMore,
    );
  }

  @override
  List<Object?> get props => [entries, page, pages, isLoadingMore];
}

class AuditLogFailure extends AuditLogState {
  const AuditLogFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
