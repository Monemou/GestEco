/// Configuration de l'application.
///
/// IMPORTANT : ajustez [apiBaseUrl] selon votre environnement de test :
/// - Émulateur Android : l'hôte de développement est `10.0.2.2` (pas `localhost`)
/// - Simulateur iOS : `localhost` ou `127.0.0.1` fonctionne normalement
/// - Appareil physique : utilisez l'adresse IP locale de votre machine (ex: 192.168.1.x)
///
/// Le plus simple est de passer la valeur au lancement :
///   flutter run --dart-define=API_BASE_URL=http://192.168.1.42:8000
class AppConfig {
  static const String apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );
}
