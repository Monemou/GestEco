import 'package:dio/dio.dart';
import 'constants.dart';
import 'token_storage.dart';

/// Signal levé quand la session ne peut plus être maintenue (refresh échoué) —
/// l'app doit rediriger vers l'écran de connexion. Voir main.dart / AuthProvider.
class SessionExpiredException implements Exception {}

class ApiClient {
  ApiClient._internal() {
    _dio = Dio(BaseOptions(
      baseUrl: AppConfig.apiBaseUrl,
      connectTimeout: const Duration(seconds: 12),
      receiveTimeout: const Duration(seconds: 12),
      headers: {'Content-Type': 'application/json'},
    ));

    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await TokenStorage.instance.accessToken;
        if (token != null) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        handler.next(options);
      },
      onError: (DioException error, handler) async {
        final isUnauthorized = error.response?.statusCode == 401;
        final alreadyRetried = error.requestOptions.extra['retried'] == true;
        final refresh = await TokenStorage.instance.refreshToken;

        if (isUnauthorized && !alreadyRetried && refresh != null) {
          try {
            final newAccess = await _refreshAccessToken(refresh);
            await TokenStorage.instance.saveAccessToken(newAccess);

            final retryOptions = error.requestOptions;
            retryOptions.headers['Authorization'] = 'Bearer $newAccess';
            retryOptions.extra['retried'] = true;

            final response = await _dio.fetch(retryOptions);
            return handler.resolve(response);
          } catch (_) {
            await TokenStorage.instance.clear();
            return handler.reject(DioException(
              requestOptions: error.requestOptions,
              error: SessionExpiredException(),
            ));
          }
        }

        handler.next(error);
      },
    ));
  }

  static final ApiClient instance = ApiClient._internal();
  late final Dio _dio;

  Dio get dio => _dio;

  Future<String> _refreshAccessToken(String refresh) async {
    // Requête hors intercepteur (pas de Bearer token nécessaire ici) pour éviter toute boucle.
    final plainDio = Dio(BaseOptions(baseUrl: AppConfig.apiBaseUrl));
    final response = await plainDio.post('/api/auth/refresh/', data: {'refresh': refresh});
    return response.data['access'] as String;
  }

  // --- Helpers CRUD génériques, à l'image de resources.js côté frontend ---

  Future<Map<String, dynamic>> list(String path, {Map<String, dynamic>? params}) async {
    final res = await _dio.get(path, queryParameters: params);
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> get(String path) async {
    final res = await _dio.get(path);
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> create(String path, Map<String, dynamic> payload) async {
    final res = await _dio.post(path, data: payload);
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> update(String path, Map<String, dynamic> payload) async {
    final res = await _dio.patch(path, data: payload);
    return res.data as Map<String, dynamic>;
  }

  Future<void> remove(String path) async {
    await _dio.delete(path);
  }
}
