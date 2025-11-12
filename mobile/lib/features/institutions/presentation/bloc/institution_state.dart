part of 'institution_bloc.dart';

abstract class InstitutionState extends Equatable {
  const InstitutionState();

  @override
  List<Object?> get props => [];
}

class InstitutionInitial extends InstitutionState {
  const InstitutionInitial();
}

class InstitutionLoading extends InstitutionState {
  const InstitutionLoading();
}

class InstitutionsLoaded extends InstitutionState {
  const InstitutionsLoaded(this.institutions);

  final List<Institution> institutions;

  @override
  List<Object?> get props => [institutions];
}

class DirectoryLoaded extends InstitutionState {
  const DirectoryLoaded({
    required this.institutions,
    required this.search,
    required this.category,
  });

  final List<InstitutionDirectoryItem> institutions;
  final String search;
  final String? category;

  @override
  List<Object?> get props => [institutions, search, category];
}

class InstitutionFailure extends InstitutionState {
  const InstitutionFailure(this.message);

  final String message;

  @override
  List<Object?> get props => [message];
}
