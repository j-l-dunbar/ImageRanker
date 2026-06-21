#%%
from imageranker_utils import *
deleted = []
target_path = './test_images'
centres_w_amp = [[1000,16], [1100, 32]]
image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv')
#%%
# imgs_in_target = check_for_imgs(target_path)
# print(f'{imgs_in_target}')
# #%%
# ratings_path = os.path.join(target_path, 'ratings.csv')
# print(f'{ratings_path=}')
# alt_ratings_path = os.path.join(target_path, 'ratings - Copy.csv')
# # print(f'{alt_ratings_path=}')
# #%%
# ratings = get_ratings_file(ratings_path)
# # print(f'{ratings=}')
# alt_ratings = get_ratings_file(alt_ratings_path)
# # print(f'{alt_ratings=}')
# #%%
# missing_imgs = imgs_missing_rating(image_list, ratings)
# print(f'{missing_imgs=}')
# #%%
# ratings, count = populate_missing_imgs(image_list, ratings, alt_ratings)
# # print(f'{ratings=}')
# print(f'{count=}')
# #%%
# save_updated_ratings(ratings, ratings_path)
# #%%
# df_ratings = read_csv_df(ratings_path)
# print(f'{df_ratings=}')
# #%%
# centres_w_amp = [[1000,16], [1100, 32]]
# # fig_score_hist = show_score_hist(ratings.values(), centres_w_amp)
# #%%
# # init_img_ratings(target_path, fname_ratings)
#%%
score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
print(f'{score_windows=}')
valid_imgs = slice_valid_imgs(ratings, score_windows)
print(f'{valid_imgs=}')
img_batch = select_batch(valid_imgs, 20)
print(f'{img_batch=}')
#%%
batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=20)
print(f'{batch_imgs=}')

