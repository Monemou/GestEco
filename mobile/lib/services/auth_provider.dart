import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import '../core/api_client.dart';
import '../core/constants.dart';
import '../core/token_storage.dart';
import '../models/models.dart';

enum AppRole { staff, famille, inconnu }

/// Gère la session utilisateur et détermine le rôle applicatif.
///
/// Il n'y a pas d'endpoint "qui suis-je" dédié côté backend : le rôle est
/// déduit en interrogeant /api/rh/personnel/ (filtré côté serveur pour ne
/// renvoyer que la fiche du compte connecté) puis, à défaut, /api/eleves/eleves/
/// (qui renvoie l'élève lui-même, ou tous les enfants liés à un compte parent).
class AuthProvider extends ChangeNotifier {
  bool _isAuthenticated = false;
  bool _isLoading = false;
  String? _username;
  String? _error;

  AppRole _role = AppRole.inconnu;
  Personnel? _personnel;
  List<Eleve> _elevesLies = [];
  int? _selectedEleveId;

  bool get isAuthenticated => _isAuthenticated;
  bool get isLoading => _isLoading;
  String? get username => _username;
  String? get error => _error;

  AppRole get role => _role;
  Personnel? get personnel => _personnel;
  List<Eleve> get elevesLies => _elevesLies;
  int? get selectedEleveId => _selectedEleveId;

  bool get isEnseignant => _personnel?.posteIntitule?.toLowerCase().contains('enseignant') ?? false;

  String get displayName {
    if (_personnel != null) return _personnel!.displayName;
    if (_elevesLies.isNotEmpty) return _elevesLies.first.displayName;
    return _username ?? '';
  }

  void selectEleve(int id) {
    _selectedEleveId = id;
    notifyListeners();
  }

  /// À appeler au démarrage de l'app pour restaurer une session existante.
  Future<void> restoreSession() async {
    final token = await TokenStorage.instance.accessToken;
    if (token == null) return;

    _isAuthenticated = true;
    _username = await TokenStorage.instance.username;
    notifyListeners();

    try {
      await _loadProfile();
    } catch (_) {
      await logout();
    }
  }

  Future<bool> login(String username, String password) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final plainDio = Dio(BaseOptions(baseUrl: AppConfig.apiBaseUrl));
      final response = await plainDio.post('/api/auth/login/', data: {
        'username': username,
        'password': password,
      });

      await TokenStorage.instance.saveTokens(
        access: response.data['access'],
        refresh: response.data['refresh'],
        username: username,
      );

      _isAuthenticated = true;
      _username = username;
      await _loadProfile();
      return true;
    } on DioException {
      _error = "Identifiants incorrects. Vérifiez votre nom d'utilisateur et votre mot de passe.";
      return false;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> _loadProfile() async {
    try {
      final personnelRes = await ApiClient.instance.list('/api/rh/personnel/');
      final results = (personnelRes['results'] as List?) ?? [];
      if (results.isNotEmpty) {
        _personnel = Personnel.fromJson(results.first as Map<String, dynamic>);
        _role = AppRole.staff;
        notifyListeners();
        return;
      }
    } catch (_) {
      // Pas de fiche personnel accessible — probablement un compte famille. On continue.
    }

    try {
      final elevesRes = await ApiClient.instance.list('/api/eleves/eleves/');
      final results = (elevesRes['results'] as List?) ?? [];
      _elevesLies = results.map((e) => Eleve.fromJson(e as Map<String, dynamic>)).toList();
      if (_elevesLies.isNotEmpty) {
        _role = AppRole.famille;
        _selectedEleveId = _elevesLies.first.id;
      }
    } catch (_) {
      _role = AppRole.inconnu;
    }
    notifyListeners();
  }

  Future<void> logout() async {
    await TokenStorage.instance.clear();
    _isAuthenticated = false;
    _username = null;
    _role = AppRole.inconnu;
    _personnel = null;
    _elevesLies = [];
    _selectedEleveId = null;
    notifyListeners();
  }
}
