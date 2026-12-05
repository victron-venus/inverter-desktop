buildscript {
    repositories {
        google()
        mavenCentral()
    }
    dependencies {
        val agpVersion = "8.13.2"
        // CodeQL's java-kotlin extractor rejects Kotlin above 2.4.30, and the
        // Android job runs it over this build. 2.4.21 is the newest accepted
        // release; lift this together with a CodeQL action that supports 2.5.
        val kotlinPluginVersion = "2.4.21"
        classpath("com.android.tools.build:gradle:$agpVersion")
        classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlinPluginVersion")
    }
}

allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

tasks.register("clean").configure {
    delete("build")
}
