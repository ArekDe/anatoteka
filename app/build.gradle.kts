import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.ksp)
    alias(libs.plugins.roborazzi)
}

// Klucz do podpisywania wydań leży poza repozytorium, a wskazuje go wpis „podpis=” w local.properties.
// Bez niego aplikacja też się zbuduje, tylko wersja release wyjdzie niepodpisana.
fun read(path: Any) = Properties().apply { file(path).takeIf { it.exists() }?.reader()?.use(::load) }
val signing = read(rootProject.file("local.properties")).getProperty("podpis")?.let(::read)?.takeIf { it.containsKey("plik") }

android {
    namespace = "io.github.arekde.anatoteka"
    compileSdk = 37

    defaultConfig {
        applicationId = "io.github.arekde.anatoteka"
        minSdk = 26
        targetSdk = 37
        versionCode = 4
        versionName = "0.4.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    signingConfigs {
        if (signing != null) create("release") {
            storeFile = file(signing.getProperty("plik"))
            storePassword = signing.getProperty("haslo")
            keyAlias = signing.getProperty("alias")
            keyPassword = signing.getProperty("haslo")
        }
    }
    buildTypes {
        release {
            signingConfig = signingConfigs.findByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { compose = true }
    // Lista bibliotek zaszyfrowana kluczem Google przydaje się tylko w Google Play, a pobierający nie mogą jej odczytać.
    dependenciesInfo { includeInApk = false }
    // W Google Play telefon dostawałby tylko swój język, a tutaj można go zmienić w ustawieniach.
    bundle { language { enableSplit = false } }
    androidResources {
        noCompress += "webp"
        // Biblioteki mają napisy w kilkudziesięciu językach. Bez tego telefon po francusku brałby francuskie zamiast angielskich.
        localeFilters += listOf("en", "de", "es", "pl", "ru")
    }
    testOptions.unitTests.isIncludeAndroidResources = true
    testOptions.unitTests.all { it.maxParallelForks = 4 }
}

ksp { arg("room.schemaLocation", "$projectDir/schemas") }

dependencies {
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.material3)
    implementation(libs.activity.compose)
    implementation(libs.lifecycle.viewmodel)
    implementation(libs.lifecycle.runtime)
    implementation(libs.navigation)
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    ksp(libs.room.compiler)
    implementation(libs.serialization.json)

    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.junit)
    testImplementation(libs.coroutines.test)
    testImplementation(libs.robolectric)
    testImplementation(libs.compose.test)
    testImplementation(libs.roborazzi)
    testImplementation(libs.roborazzi.compose)
    debugImplementation(libs.compose.test.manifest)
    androidTestImplementation(libs.test.runner)
    androidTestImplementation(libs.test.ext.junit)
}
