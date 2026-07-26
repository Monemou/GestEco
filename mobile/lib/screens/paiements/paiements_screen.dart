import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';
import '../../widgets/stamp_badge.dart';

class PaiementsScreen extends StatefulWidget {
  final int? eleveId;
  const PaiementsScreen({super.key, this.eleveId});

  @override
  State<PaiementsScreen> createState() => _PaiementsScreenState();
}

class _PaiementsScreenState extends State<PaiementsScreen> {
  late Future<List<Paiement>> _future;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<List<Paiement>> _load() async {
    final res = await ApiClient.instance.list('/api/finances/paiements/', params: {
      if (widget.eleveId != null) 'eleve': widget.eleveId,
      'ordering': '-date_paiement',
      'page_size': 100,
    });
    final results = (res['results'] as List?) ?? [];
    return results.map((e) => Paiement.fromJson(e as Map<String, dynamic>)).toList();
  }

  StampTone _statutTone(String statut) {
    switch (statut) {
      case 'validé':
        return StampTone.positif;
      case 'en attente':
        return StampTone.attente;
      case 'annulé':
        return StampTone.negatif;
      default:
        return StampTone.neutre;
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Paiements')),
      body: FutureBuilder<List<Paiement>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) return const LoadingState();
          if (snapshot.hasError) {
            return ErrorState(message: 'Impossible de charger les paiements.', onRetry: () => setState(() => _future = _load()));
          }
          final paiements = snapshot.data ?? [];
          if (paiements.isEmpty) return const EmptyState(message: 'Aucun paiement enregistré.');

          return RefreshIndicator(
            onRefresh: () async => setState(() => _future = _load()),
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: paiements.length,
              itemBuilder: (context, i) {
                final p = paiements[i];
                return RegistryCard(
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(p.fraisType, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                            const SizedBox(height: 3),
                            Text('Reçu ${p.numeroRecu}', style: AppTheme.mono(size: 11, color: AppColors.slate)),
                            const SizedBox(height: 3),
                            Text(p.modePaiement, style: const TextStyle(fontSize: 12, color: AppColors.slate)),
                          ],
                        ),
                      ),
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          Text('${p.montantPaye} GNF', style: AppTheme.mono(size: 13.5, weight: FontWeight.w700, color: AppColors.sage)),
                          const SizedBox(height: 6),
                          StampBadge(label: p.statut, tone: _statutTone(p.statut)),
                        ],
                      ),
                    ],
                  ),
                );
              },
            ),
          );
        },
      ),
    );
  }
}
