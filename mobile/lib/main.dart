import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'api_config.dart';

void main() {
  runApp(const SafeRideApp());
}

class SafeRideApp extends StatelessWidget {
  const SafeRideApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SafeRide',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(primarySwatch: Colors.indigo, useMaterial3: true),
      home: const TripScreen(),
    );
  }
}

class TripScreen extends StatefulWidget {
  const TripScreen({super.key});

  @override
  State<TripScreen> createState() => _TripScreenState();
}

class _TripScreenState extends State<TripScreen> {
  final _districtController = TextEditingController();
  final _hourController = TextEditingController(text: "23");

  bool _loading = false;
  Map<String, dynamic>? _result;
  String? _error;

  Future<void> _predictRisk() async {
    final district = _districtController.text.trim();
    final hour = int.tryParse(_hourController.text.trim());

    if (district.isEmpty || hour == null || hour < 0 || hour > 23) {
      setState(() {
        _error = "Enter a valid district and hour (0–23).";
        _result = null;
      });
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
      _result = null;
    });

    try {
      final response = await http.post(
        Uri.parse("$apiBaseUrl/predict-risk"),
        headers: {"Content-Type": "application/json"},
        body: jsonEncode({"district_name": district, "hour": hour}),
      );

      if (response.statusCode == 200) {
        setState(() {
          _result = jsonDecode(response.body);
        });
      } else {
        setState(() {
          _error = "API error: ${response.statusCode}";
        });
      }
    } catch (e) {
      setState(() {
        _error = "Network error: $e";
      });
    } finally {
      setState(() {
        _loading = false;
      });
    }
  }

  Color _riskColor(String? level) {
    switch (level) {
      case "High":
        return Colors.red;
      case "Medium":
        return Colors.orange;
      case "Low":
        return Colors.green;
      default:
        return Colors.grey;
    }
  }

  @override
  Widget build(BuildContext context) {
    final risk = _result?["risk_level"] as String?;

    return Scaffold(
      appBar: AppBar(title: const Text("SafeRide")),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: ListView(
          children: [
            const Text(
              "Trip details",
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _districtController,
              decoration: const InputDecoration(
                labelText: "District",
                hintText: "e.g. Mumbai, Tiruppur, Tarn Taran",
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _hourController,
              keyboardType: TextInputType.number,
              decoration: const InputDecoration(
                labelText: "Travel hour (0–23)",
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _loading ? null : _predictRisk,
              child: _loading
                  ? const SizedBox(
                      height: 20,
                      width: 20,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Text("Check route risk"),
            ),
            const SizedBox(height: 16),
            if (_error != null)
              Text(_error!, style: const TextStyle(color: Colors.red)),
            if (_result != null)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        "Risk: $risk",
                        style: TextStyle(
                          fontSize: 22,
                          fontWeight: FontWeight.bold,
                          color: _riskColor(risk),
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(_result!["reason"] ?? ""),
                      const SizedBox(height: 8),
                      Text(
                        _result!["recommendation"] ?? "",
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        "District avg: ${_result!["district_avg_count"]}  |  Percentile: ${_result!["risk_percentile"]}  |  Trip ID: ${_result!["trip_id"]}",
                        style: const TextStyle(fontSize: 12, color: Colors.grey),
                      ),
                      const SizedBox(height: 16),
                      ElevatedButton.icon(
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.red,
                          foregroundColor: Colors.white,
                        ),
                        onPressed: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) => const CalculatorScreen(),
                            ),
                          );
                        },
                        icon: const Icon(Icons.warning),
                        label: const Text("Open Disguised Calculator (Sem 4 demo)"),
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class CalculatorScreen extends StatefulWidget {
  const CalculatorScreen({super.key});

  @override
  State<CalculatorScreen> createState() => _CalculatorScreenState();
}

class _CalculatorScreenState extends State<CalculatorScreen> {
  String _display = "";
  final String _secretPin = "1234";

  void _onKey(String key) {
    setState(() {
      if (key == "C") {
        _display = "";
      } else if (key == "=") {
        if (_display == _secretPin) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text("Alert cancelled (PIN correct).")),
          );
          _display = "";
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text("Incorrect PIN. Alert continues.")),
          );
        }
      } else {
        _display += key;
      }
    });
  }

  Widget _key(String label) {
    return Expanded(
      child: Padding(
        padding: const EdgeInsets.all(4),
        child: ElevatedButton(
          onPressed: () => _onKey(label),
          child: Text(label, style: const TextStyle(fontSize: 20)),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Calculator")),
      body: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          children: [
            Container(
              alignment: Alignment.centerRight,
              padding: const EdgeInsets.all(12),
              child: Text(
                _display.isEmpty ? "0" : _display,
                style: const TextStyle(fontSize: 32),
              ),
            ),
            const Text(
              "Enter secret PIN and press = to cancel alert (demo)",
              style: TextStyle(fontSize: 12, color: Colors.grey),
            ),
            const SizedBox(height: 8),
            Row(children: [_key("1"), _key("2"), _key("3")]),
            Row(children: [_key("4"), _key("5"), _key("6")]),
            Row(children: [_key("7"), _key("8"), _key("9")]),
            Row(children: [_key("C"), _key("0"), _key("=")]),
          ],
        ),
      ),
    );
  }
}