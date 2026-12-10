package com.twindesk.client;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.GestureDescription;
import android.graphics.Path;
import android.view.accessibility.AccessibilityEvent;

public class TwinDeskAccessibilityService extends AccessibilityService {
    private static TwinDeskAccessibilityService instance;
    @Override public void onServiceConnected() { super.onServiceConnected(); instance = this; }
    @Override public void onAccessibilityEvent(AccessibilityEvent event) {}
    @Override public void onInterrupt() {}
    @Override public void onDestroy() { if (instance == this) instance = null; super.onDestroy(); }
    public static void tapCenter() {
        if (instance == null) return;
        android.util.DisplayMetrics dm = instance.getResources().getDisplayMetrics();
        float x = dm.widthPixels / 2f, y = dm.heightPixels / 2f;
        Path p = new Path(); p.moveTo(x, y);
        GestureDescription.StrokeDescription s = new GestureDescription.StrokeDescription(p, 0, 90);
        instance.dispatchGesture(new GestureDescription.Builder().addStroke(s).build(), null, null);
    }
    public static void moveFromPc(int pcX, int pcY) {
        if (instance == null) return;
        android.util.DisplayMetrics dm = instance.getResources().getDisplayMetrics();
        float x = Math.max(1, Math.min(dm.widthPixels - 1, pcX % dm.widthPixels));
        float y = Math.max(1, Math.min(dm.heightPixels - 1, pcY % dm.heightPixels));
        Path p = new Path(); p.moveTo(x, y);
        GestureDescription.StrokeDescription s = new GestureDescription.StrokeDescription(p, 0, 60);
        instance.dispatchGesture(new GestureDescription.Builder().addStroke(s).build(), null, null);
    }
}
