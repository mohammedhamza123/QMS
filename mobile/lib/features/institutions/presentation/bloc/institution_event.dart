part of 'institution_bloc.dart';

abstract class InstitutionEvent extends Equatable {
  const InstitutionEvent();

  @override
  List<Object?> get props => [];
}

class InstitutionsLoadRequested extends InstitutionEvent {
  const InstitutionsLoadRequested();
}

class DirectoryLoadRequested extends InstitutionEvent {
  const DirectoryLoadRequested({this.search, this.category});

  final String? search;
  final String? category;

  @override
  List<Object?> get props => [search, category];
}

class DirectorySearchChanged extends InstitutionEvent {
  const DirectorySearchChanged(this.search);

  final String search;

  @override
  List<Object?> get props => [search];
}

class DirectoryCategoryChanged extends InstitutionEvent {
  const DirectoryCategoryChanged(this.category);

  final String? category;

  @override
  List<Object?> get props => [category];
}
