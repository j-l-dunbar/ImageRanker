from imageranker_utils import *
deleted = []
target_path = './test_images'
centres_w_amp = [[1000,16], [1100, 32]]
image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv')
score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=20)
# print(f'{batch_imgs=}')

checked_hash = []
img1, img2 = choose_img_pair(batch_imgs, checked_hash)
checked_hash = gen_pair_hash(img1, img2, checked_hash)
print(f'{checked_hash=}')

fig, axes = setup_plots()

update_images(fig, axes, img1, img2, ratings, target_path, i=0, update_strength=64)

