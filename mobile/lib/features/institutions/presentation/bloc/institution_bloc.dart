import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../../../core/usecase/usecase.dart';
import '../../domain/entities/institution.dart';
import '../../domain/usecases/get_institutions.dart';

part 'institution_event.dart';
part 'institution_state.dart';

class InstitutionBloc extends Bloc<InstitutionEvent, InstitutionState> {
  InstitutionBloc({
    required GetInstitutions getInstitutions,
    required GetInstitutionDirectory getDirectory,
  }) : _getInstitutions = getInstitutions,
       _getDirectory = getDirectory,
       super(const InstitutionInitial()) {
    on<InstitutionsLoadRequested>(_onLoadRequested);
    on<DirectoryLoadRequested>(_onDirectoryLoadRequested);
    on<DirectorySearchChanged>(_onDirectorySearchChanged);
    on<DirectoryCategoryChanged>(_onDirectoryCategoryChanged);
  }

  final GetInstitutions _getInstitutions;
  final GetInstitutionDirectory _getDirectory;

  Future<void> _onLoadRequested(
    InstitutionsLoadRequested event,
    Emitter<InstitutionState> emit,
  ) async {
    emit(const InstitutionLoading());
    final result = await _getInstitutions(const NoParams());
    result.fold(
      (failure) => emit(InstitutionFailure(failure.message)),
      (institutions) => emit(InstitutionsLoaded(institutions)),
    );
  }

  Future<void> _onDirectoryLoadRequested(
    DirectoryLoadRequested event,
    Emitter<InstitutionState> emit,
  ) async {
    emit(const InstitutionLoading());
    final result = await _getDirectory(
      DirectoryParams(search: event.search, category: event.category),
    );
    result.fold(
      (failure) => emit(InstitutionFailure(failure.message)),
      (institutions) => emit(
        DirectoryLoaded(
          institutions: institutions,
          search: event.search ?? '',
          category: event.category,
        ),
      ),
    );
  }

  Future<void> _onDirectorySearchChanged(
    DirectorySearchChanged event,
    Emitter<InstitutionState> emit,
  ) async {
    final currentCategory = state is DirectoryLoaded
        ? (state as DirectoryLoaded).category
        : null;
    add(
      DirectoryLoadRequested(search: event.search, category: currentCategory),
    );
  }

  Future<void> _onDirectoryCategoryChanged(
    DirectoryCategoryChanged event,
    Emitter<InstitutionState> emit,
  ) async {
    final currentSearch = state is DirectoryLoaded
        ? (state as DirectoryLoaded).search
        : '';
    add(
      DirectoryLoadRequested(search: currentSearch, category: event.category),
    );
  }
}
