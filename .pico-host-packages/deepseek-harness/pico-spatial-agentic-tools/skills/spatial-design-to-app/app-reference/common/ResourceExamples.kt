package com.example.appreference.resources

import android.content.Context
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import coil.ImageLoader
import coil.compose.AsyncImage
import coil.compose.rememberAsyncImagePainter
import coil.decode.SvgDecoder
import com.pico.spatial.ui.design.Icon

// Create once in the app's loader owner, not once per list item.
fun createSharedImageLoader(context: Context): ImageLoader =
    ImageLoader.Builder(context.applicationContext)
       .components { add(SvgDecoder.Factory()) }
       .build()

@Composable
fun AcceptedArtwork(
    packagedAssetPath: String,
    description: String?,
    loader: ImageLoader,
    modifier: Modifier = Modifier,
    scale: ContentScale = ContentScale.Fit,
) {
    // Preserve the artwork's original palette; fit and clipping come from the accepted design.
    AsyncImage(model = "file:///android_asset/$packagedAssetPath",
        imageLoader = loader, contentDescription = description,
        modifier = modifier, contentScale = scale)
}

@Composable
fun AcceptedIdentityArtworkExample(
    packagedAssetPath: String,
    description: String?,
    loader: ImageLoader,
) {
    // This example's accepted design specifies 96dp bounds and a 24dp corner radius.
    AcceptedArtwork(
        packagedAssetPath = packagedAssetPath,
        description = description,
        loader = loader,
        modifier = Modifier.size(96.dp).clip(RoundedCornerShape(24.dp)),
    )
}

@Composable
fun AcceptedMonochromeIcon(
    packagedAssetPath: String,
    description: String?,
    loader: ImageLoader,
    modifier: Modifier = Modifier,
    acceptedTint: Color? = null,
) {
    val painter = rememberAsyncImagePainter(
        model = "file:///android_asset/$packagedAssetPath", imageLoader = loader)
    if (acceptedTint == null) {
        // Omit tint so the actual owning component supplies its content color.
        Icon(painter = painter, contentDescription = description, modifier = modifier)
    } else {
        Icon(painter = painter, contentDescription = description,
            modifier = modifier, tint = acceptedTint)
    }
}
