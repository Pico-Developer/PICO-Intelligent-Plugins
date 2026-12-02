# Spatial Entry Examples

Use these examples only in the selected Spatial output or source set, after the
preservation and output choices in `porting-android-app` have been resolved.
Verify the exact APIs and metadata against the selected SDK. A shared APK also
needs a working mobile entry and guarded Spatial initialization.

## Manifest

Example manifest structure for a default window container:

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <application
        android:name=".MyApplication">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:label="@string/app_name"
            android:theme="@style/AppTheme">

            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

            <meta-data
                android:name="pico.spatial.windowcontainer.id"
                android:value="MyAppHome" />
            <meta-data
                android:name="pico.spatial.windowcontainer.style"
                android:value="1" />
            <meta-data
                android:name="pico.spatial.windowcontainer.defaultsize"
                android:value="1080x720" />
            <meta-data
                android:name="pico.spatial.windowcontainer.defaultsize.unit"
                android:value="dp" />
            <meta-data
                android:name="pico.spatial.windowcontainer.materialbackground"
                android:value="1" />
        </activity>

    </application>
</manifest>
```

Example manifest structure for a default stage:

```xml
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <application
        android:name=".platform.SpatialApplication"
        android:dataExtractionRules="@xml/data_extraction_rules"
        android:fullBackupContent="@xml/backup_rules"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.SpatialApp"
        tools:targetApi="31">

        <activity
            android:name=".platform.LaunchActivity"
            android:exported="true"
            android:theme="@style/Theme.SpatialApp">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

            <meta-data
                android:name="pico.spatial.stage.id"
                android:value="your_stage_name" />
            <meta-data
                android:name="pico.spatial.stage.style"
                android:value="1" />
        </activity>
    </application>
</manifest>
```

## Application Registration

Example:

```kotlin
class MyApplication : Application() {

    override fun onCreate() {
        super.onCreate()

        launch(::mainApp)
    }
}
```

## Activity and Container Content

Example:

```kotlin
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            Home()
        }
    }
}
```

Spatial-style structure:

```kotlin
class MainActivity : ComponentActivity() {
    private val spatialDelegate: SpatialActivityDelegate by SpatialActivityDelegate()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        spatialDelegate.setSpatialContent()
    }
}

fun mainApp(scope: SpatialAppScope) = with(scope) {
    DefaultWindowContainer {
        Home()
    }
}
```
