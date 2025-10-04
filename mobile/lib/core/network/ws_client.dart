import 'dart:async';
import 'dart:convert';

import 'package:web_socket_channel/web_socket_channel.dart';

import '../constants/api_constants.dart';

class WsClient {
  WebSocketChannel? _channel;
  StreamSubscription<dynamic>? _subscription;
  final _controller = StreamController<Map<String, dynamic>>.broadcast();

  Stream<Map<String, dynamic>> get messages => _controller.stream;

  Future<void> connect({
    required int serviceTypeId,
    required String accessToken,
  }) async {
    await disconnect();
    final uri = Uri.parse(
      ApiConstants.queueWebSocket(serviceTypeId, accessToken),
    );
    _channel = WebSocketChannel.connect(uri);
    _subscription = _channel!.stream.listen((event) {
      if (event is String) {
        _controller.add(jsonDecode(event) as Map<String, dynamic>);
      } else if (event is List<int>) {
        _controller.add(jsonDecode(utf8.decode(event)) as Map<String, dynamic>);
      }
    }, onError: _controller.addError);
    Timer.periodic(const Duration(seconds: 30), (_) {
      _channel?.sink.add('ping');
    });
  }

  Future<void> disconnect() async {
    await _subscription?.cancel();
    await _channel?.sink.close();
    _subscription = null;
    _channel = null;
  }

  Future<void> dispose() async {
    await disconnect();
    await _controller.close();
  }
}
