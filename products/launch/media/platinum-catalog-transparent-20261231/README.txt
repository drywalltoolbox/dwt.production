Platinum catalog product image package

94 mapped product gallery images exported as PNG with alpha transparency.
Each image is named from its source WebP filename. catalog-image-manifest.csv maps each output to source image, SKU/product associations, source/output SHA-256, pixel dimensions, alpha counts, and removal model.

Source set: products/launch/media/fresh-catalog-media-20261028/media
Source mapping: products/launch/media/fresh-catalog-media-20261028/catalog-gallery-manifest.csv
Only images whose source filename begins with platinum_ were included. Source files were preserved.

Background removal used local rembg U2Net with alpha matting, except platinum_pt_8fb_03.png which used BirefNet after visual review. A four-pixel transparent perimeter was enforced. All outputs were verified as RGBA PNGs with transparent corner pixels.
