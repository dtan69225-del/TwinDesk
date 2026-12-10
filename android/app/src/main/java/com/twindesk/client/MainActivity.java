package com.twindesk.client;

import android.app.Activity;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.*;
import okhttp3.*;
import org.json.JSONObject;
import java.util.concurrent.TimeUnit;

public class MainActivity extends Activity {
    private EditText ip;
    private TextView status;
    private OkHttpClient client;
    private WebSocket socket;

    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        client = new OkHttpClient.Builder()
                .connectTimeout(8, TimeUnit.SECONDS)
                .readTimeout(0, TimeUnit.MILLISECONDS)
                .build();

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(36, 48, 36, 36);
        box.setGravity(Gravity.CENTER_HORIZONTAL);

        TextView title = new TextView(this);
        title.setText("TwinDesk");
        title.setTextSize(28);
        box.addView(title);

        ip = new EditText(this);
        ip.setSingleLine(true);
        ip.setInputType(android.text.InputType.TYPE_CLASS_TEXT |
                android.text.InputType.TYPE_TEXT_VARIATION_URI);
        ip.setHint("IP máy tính, ví dụ 192.168.1.23");
        box.addView(ip);

        Button connect = new Button(this);
        connect.setText("KẾT NỐI");
        box.addView(connect);

        Button access = new Button(this);
        access.setText("MỞ CÀI ĐẶT TRỢ NĂNG");
        box.addView(access);

        status = new TextView(this);
        status.setText("Chưa kết nối");
        status.setPadding(0, 30, 0, 0);
        box.addView(status);

        setContentView(box);
        connect.setOnClickListener(v -> connect());
        access.setOnClickListener(v -> startActivity(
                new android.content.Intent(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS)));
    }

    private void connect() {
        String address = ip.getText().toString().trim();
        if (address.isEmpty()) {
            status.setText("Vui lòng nhập IP máy tính.");
            return;
        }

        try {
            // OkHttp HttpUrl accepts http/https; WebSocket upgrades automatically.
            String endpoint = address;
            if (endpoint.startsWith("ws://")) {
                endpoint = "http://" + endpoint.substring(5);
            } else if (endpoint.startsWith("wss://")) {
                endpoint = "https://" + endpoint.substring(6);
            } else if (!endpoint.startsWith("http://") && !endpoint.startsWith("https://")) {
                endpoint = "http://" + endpoint;
            }

            HttpUrl parsed = HttpUrl.parse(endpoint);
            if (parsed == null || parsed.host().isEmpty() ||
                    !(parsed.scheme().equals("http") || parsed.scheme().equals("https"))) {
                status.setText("Địa chỉ không hợp lệ. Hãy nhập IP, ví dụ 192.168.1.23");
                return;
            }

            // Accept both 192.168.1.23 and 192.168.1.23:8765.
            String authority = endpoint.substring(endpoint.indexOf("://") + 3);
            authority = authority.split("/", 2)[0];
            int colon = authority.lastIndexOf(':');
            boolean hasPort = colon > authority.lastIndexOf(']') && colon >= 0;
            HttpUrl.Builder urlBuilder = parsed.newBuilder();
            if (!hasPort) urlBuilder.port(8765);
            HttpUrl url = urlBuilder.build();

            if (socket != null) {
                socket.cancel();
                socket = null;
            }

            status.setText("Đang kết nối tới " + url.host() + ":" + url.port() + "...");
            Request req = new Request.Builder().url(url).build();
            socket = client.newWebSocket(req, new WebSocketListener() {
                @Override public void onOpen(WebSocket ws, Response response) {
                    runOnUiThread(() -> status.setText("Đã kết nối máy tính."));
                }
                @Override public void onMessage(WebSocket ws, String text) {
                    try {
                        JSONObject obj = new JSONObject(text);
                        if ("move".equals(obj.optString("type"))) {
                            TwinDeskAccessibilityService.moveFromPc(
                                    obj.optInt("x"), obj.optInt("y"));
                        } else if ("click".equals(obj.optString("type")) &&
                                obj.optBoolean("pressed")) {
                            TwinDeskAccessibilityService.tapCenter();
                        }
                    } catch (Exception ignored) {}
                }
                @Override public void onFailure(WebSocket ws, Throwable t, Response response) {
                    runOnUiThread(() -> status.setText(
                            "Không kết nối được: " +
                            (t.getMessage() == null ? "kiểm tra Wi-Fi/IP/Port" : t.getMessage())));
                }
                @Override public void onClosed(WebSocket ws, int code, String reason) {
                    runOnUiThread(() -> status.setText("Đã ngắt kết nối."));
                }
            });
        } catch (Exception e) {
            status.setText("Địa chỉ hoặc kết nối không hợp lệ. Kiểm tra lại IP và Port 8765.");
        }
    }

    @Override protected void onDestroy() {
        if (socket != null) socket.close(1000, "app closed");
        if (client != null) client.dispatcher().executorService().shutdown();
        super.onDestroy();
    }
}
