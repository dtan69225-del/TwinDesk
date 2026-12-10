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
        client = new OkHttpClient.Builder().readTimeout(0, TimeUnit.MILLISECONDS).build();
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(36, 48, 36, 36);
        box.setGravity(Gravity.CENTER_HORIZONTAL);
        TextView title = new TextView(this); title.setText("TwinDesk"); title.setTextSize(28);
        box.addView(title);
        ip = new EditText(this); ip.setSingleLine(true); ip.setHint("IP máy tính, ví dụ 192.168.1.10");
        box.addView(ip);
        Button connect = new Button(this); connect.setText("KẾT NỐI");
        box.addView(connect);
        Button access = new Button(this); access.setText("MỞ CÀI ĐẶT TRỢ NĂNG");
        box.addView(access);
        status = new TextView(this); status.setText("Chưa kết nối"); status.setPadding(0,30,0,0);
        box.addView(status);
        setContentView(box);
        connect.setOnClickListener(v -> connect());
        access.setOnClickListener(v -> startActivity(new android.content.Intent(android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS)));
    }

    private void connect() {
        String host = ip.getText().toString().trim();
        if (host.isEmpty()) { status.setText("Vui lòng nhập IP máy tính."); return; }
        Request req = new Request.Builder().url("ws://" + host + ":8765").build();
        socket = client.newWebSocket(req, new WebSocketListener() {
            @Override public void onOpen(WebSocket ws, Response response) { runOnUiThread(() -> status.setText("Đã kết nối máy tính.")); }
            @Override public void onMessage(WebSocket ws, String text) {
                try {
                    JSONObject obj = new JSONObject(text);
                    if ("move".equals(obj.optString("type"))) TwinDeskAccessibilityService.moveFromPc(obj.optInt("x"), obj.optInt("y"));
                    else if ("click".equals(obj.optString("type")) && obj.optBoolean("pressed")) TwinDeskAccessibilityService.tapCenter();
                } catch (Exception ignored) {}
            }
            @Override public void onFailure(WebSocket ws, Throwable t, Response r) { runOnUiThread(() -> status.setText("Lỗi kết nối: " + t.getMessage())); }
            @Override public void onClosed(WebSocket ws, int code, String reason) { runOnUiThread(() -> status.setText("Đã ngắt kết nối.")); }
        });
    }
    @Override protected void onDestroy() {
        if (socket != null) socket.close(1000, "app closed");
        client.dispatcher().executorService().shutdown();
        super.onDestroy();
    }
}
