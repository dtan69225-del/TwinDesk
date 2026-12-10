# Hướng dẫn build TwinDesk prototype

## Windows EXE
Cần Windows 10 và Python 3.11+. Mở CMD trong `windows`, chạy `install.bat`, sau đó `build-exe.bat`. File EXE xuất ra `windows/dist/`.

## Android APK
Cần JDK 17, Android SDK Platform 35 và Gradle 8.9. Mở thư mục `android` bằng Android Studio rồi chạy `gradle assembleDebug`. APK debug nằm ở `android/app/build/outputs/apk/debug/app-debug.apk`.

Có thể chạy workflow GitHub Actions ở tab Actions để build cả hai artifact miễn phí trong giới hạn sử dụng miễn phí của GitHub.

## Cảnh báo
Đây chỉ là prototype. Ứng dụng Android mô phỏng thao tác chạm bằng Accessibility Gesture API, không tạo con trỏ chuột hệ thống thật và chưa hỗ trợ chuyển chuột/keyboard liền mạch. Máy chủ hiện chưa có xác thực/mã hóa. Chỉ thử trên Wi-Fi riêng và không mở cổng ra Internet.
