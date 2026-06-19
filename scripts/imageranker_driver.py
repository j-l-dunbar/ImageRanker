from imageranker_utils import *

target_path = '.'
### Setup Dataframe
image_list, ratings = init_img_ratings(target_path)

### Score Images
# Select images to score
target_areas = [[1000, 16], [1064, 16]]
batch_imgs = make_image_batch(image_list, target_areas, group_size=100)

# Score pairs within batch images



