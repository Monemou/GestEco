import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Enveloppe autour de flutter_secure_storage pour la persistance des jetons JWT.
/// Utilise le Keychain sur iOS et le Keystore chiffré sur Android — jamais
/// SharedPreferences en clair pour des données d'authentification.
class TokenStorage {
  TokenStorage._();
  static final TokenStorage instance = TokenStorage._();

  final _storage = const FlutterSecureStorage();

  static const _accessKey = 'ep_access_token';
  static const _refreshKey = 'ep_refresh_token';
  static const _usernameKey = 'ep_username';

  Future<void> saveTokens({required String access, required String refresh, required String username}) async {
    await _storage.write(key: _accessKey, value: access);
    await _storage.write(key: _refreshKey, value: refresh);
    await _storage.write(key: _usernameKey, value: username);
  }

  Future<void> saveAccessToken(String access) async {
    await _storage.write(key: _accessKey, value: access);
  }

  Future<String?> get accessToken => _storage.read(key: _accessKey);
  Future<String?> get refreshToken => _storage.read(key: _refreshKey);
  Future<String?> get username => _storage.read(key: _usernameKey);

  Future<void> clear() async {
    await _storage.delete(key: _accessKey);
    await _storage.delete(key: _refreshKey);
    await _storage.delete(key: _usernameKey);
  }
}
