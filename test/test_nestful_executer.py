# -*- coding: utf-8 -*-
# 测试nestful执行器
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executerPool import ExecuterPool



def test_DSACM():
    """测试数据结构和集合管理功能"""
    
    # 测试函数调用列表 - 涵盖所有数据结构操作函数
    ground_truth = [
        # 基础数据操作
        "find_kth_largest([3, 2, 1, 5, 6, 4], 2)",
        "convert_to_float_or_string('123.45')",
        "convert_to_float_or_string('hello')",
        "to_integer_list([1.0, 2.5, 3.7, 4.0])",
        "count_elements_in_object([1, 2, 3, 4, 5])",
        "get_simplified_fraction(8, 12)",
        "combine_characters('abc', 'def')",
        "flatten_nested_list([1, [2, 3], [4, [5, 6]]])",
        "sum_or_average([1, 2, 3, 4, 5])",
        "flatten_extend([[1, 2], [3, 4], [5, 6]])",
        "list_to_string_list([1, 2.5, 'hello', True])",
        "in_place_sort([64, 34, 25, 12, 22, 11, 90])",
        "filter_array_elements([1, 5, 10, 15, 20, 25], 10, 20)",
        "create_tuple_list([10, 20, 30])",
        "count_ngrams(['the', 'quick', 'brown', 'fox'], 2)",
        
        # 字符串和文本处理
        "find_substrings('abcdef', 3)",
        "concatenate_with_commas(['apple', 'banana', 'cherry'])",
        "replace_consecutive_characters('aaabbbccc')",
        "get_initials('John Doe Smith')",
        "transform_attribute_name('user.first name')",
        "html_entities('Hello <world> & \"friends\"')",
        "trim_trailing_dot('Hello world.')",
        "find_start_end_indices('hello world', 'world')",
        "replace_hyphens('hello-world-test')",
        "find_search_term('This is a test string', 'test')",
        "remove_consecutive_spaces('hello    world   test')",
        "get_meaningful_chars('Hello, World! @#$')",
        "remove_nonalnum('Hello123!@# World')",
        "get_unicode_character_info('中')",
        "skip_first('hello')",
        "remove_spaces('hello world test')",
        
        # 数学和数值计算
        "skew_symmetric_matrix([1, 2, 3])",
        "square_root_list([1, 4, 9, 16, 25])",
        "max_change([1, 5, 3, 9, 2])",
        "get_standard_deviation([2, 4, 4, 4, 5, 5, 7, 9], 5.0)",
        "exp_v2(2, 10)",
        "sqrt_rounded_up(15)",
        "multiply_and_add(3, 4)",
        "calculate_x(2.0, 4.0)",
        "nusselt_criterion('laminar', 1000.0)",
        "format_number_with_precision(0.00012345, 3)",
        
        # 列表和数组操作
        "shift_elements([1, 2, 3, 4, 5], 2)",
        "unique_and_sorted([3, 1, 4, 1, 5, 9, 2, 6, 5])",
        "disjoint([1, 2, 3], [4, 5, 6])",
        "retrieve_cyclic_elements([1, 2, 3], 7)",
        "extract_matrix_elements([[1, 2], [3, 4], [5, 6]])",
        "split_into_parts([1, 2, 3, 4, 5, 6, 7])",
        "pad_sequence([1, 2, 3], 6, 0)",
        "select_first_and_last([[1.0, 2.5, 3.7, 4.2]])",
        "sort_and_add([[3, 1, 2], [6, 4, 5], [9, 7, 8]])",
        "append_even([1, 2, 3, 4, 5, 6, 7, 8])",
        "find_object_index([1, 2, 3, 4, 5], 3)",
        "increment_list([1, 2, 3, 4, 5])",
        "only_even([1, 2, 3, 4, 5, 6, 7, 8])",
        "replace_separators(['hello_world', 'test-case', 'normal'])",
        "find_first_index(['apple', 'banana', 'cherry'], 'banana')",
        "get_main_diagonal([[1, 2, 3], [4, 5, 6], [7, 8, 9]])",
        "unary_operator([1, 2, 3, 4])",
        "rotate_cells_clockwise([[1, 2], [3, 4]])",
        "move_negatives([1, -2, 3, -4, 5])",
        "shift_list([1, 2, 3, 4, 5], 2)",
        "sum_of_positive([1, -2, 3, -4, 5])",
        "filter_list_without_loops([1, 2, 3, 4, 5, 6, 7, 8])",
        "first_k([1, 2, 3, 4, 5], 3)",
        "sum_of_elements([1, 2, 3, 4, 5])",
        "select_first_element_of_each_list([[1, 2], [3, 4], [5, 6]])",
        "get_first_and_last_items([1, 2, 3, 4, 5, 6, 7, 8])",
        "create_list(5)",
        "find_integers([1, 2, 3, 4, 5], [3, 4, 5, 6, 7])",
        "flatten_list_dynamic([[1, 2], [3, 4], [5, 6]])",
        "find_sum_of_all_combinations([1, 2], [3, 4])",
        "find_k_max([1, 5, 2, 8, 3, 9], 3)",
        "find_index_and_value([10, 20, 30, 40], 30)",
        "add_list_elements([1, 2, 3, 4, 5])",
        "remove_all_duplicates([1, 2, 3, 2, 4, 3, 5])",
        "sum_unique_values([1, 2, 3, 2, 4, 3, 5])",
        "unique_sorted_intersection_list([1, 2, 3, 4], [3, 4, 5, 6])",
        "multiply_list([1.0, 2.0, 3.0], 2.5)",
        "convert_string_to_array('1,2,3 4 5')",
        "find_common_elements([1, 2, 3, 4], [3, 4, 5, 6])",
        "reverse_string_list(['apple', 'banana', 'cherry'])",
        
        # 查找和搜索
        "find_first_substring('hello world', 'world')",
        "find_element([[1, 2], [3, 4]], 3)",
        "find_negative([1, 2, -3, 4, -5])",
        "find_first_geq([1, 3, 5, 7, 9])",
        "find_minimum_distance([(0, 0), (3, 4), (1, 1)])",
        "find_intervals([1, 2, 3, 5, 6, 7, 9, 10, 11])",
        "pythagorean_triples(15)",
        
        # 字典和对象操作
        "select_pairs({'a': 5, 'b': 15, 'c': 8, 'd': 20})",
        "string_from_dict({'name': 'John', 'age': '30', 'city': 'New York'})",
        "get_first_key({'user': {'name': 'John', 'age': 30}})",
        "find_value_in_nested_dictionary({'a': 'hello', 'b': 'world'}, 'hello')",
        "get_fully_qualified_function_name('mypackage', 'myfunction')",
        
        # 转换和编码
        "convert_positive_int_to_binary_string(10)",
        "convert_int_to_string_with_base(255, 'binary')",
        "int_to_hex_string(255)",
        "int_list_to_hex([72, 101, 108, 108, 111])",
        "json_encode('Hello World')",
        "encode_time(3661)",
        "format_number(42)",
        "format_initializer_list([1, 2, 3, 4, 5])",
        "get_variable_type(42)",
        "decode_string_or_bytes(b'hello')",
        "strip_timezone_info('2023-01-01T12:00:00+00:00')",
        
        # 随机和生成
        "simulate_coin_toss(5)",
        "coin_toss_experiment(5)",
        "group_random_subsets([1, 2, 3, 4, 5, 6], 2)",
        "generate_char()",
        
        # 网络和URL处理
        "get_param_from_uri('http://example.com?name=John&age=30', 'name')",
        "get_branch_url('myrepo', 'main')",
        
        # 其他工具函数
        "get_build_stage(25)",
        "average_point([(1, 2), (3, 4), (5, 6)])",
        "sum_every_other([1, 2, 3, 4, 5, 6])",
        "create_list_of_even_numbers(10)",
        "compute_square_roots([1, 4, 9, 16, -2, 25])",
        "create_bulleted_list(['item1', 'item2', 'item3'], True)",
        "format_diff_minutes(2)",
        "generate_uuid_from_string('test')",
        "split_with_escape('a,b\\,c,d', ',')",
        "get_param_value('test', 'default', True)"
    ]
    
    # 创建执行器池
    pool = ExecuterPool()
    executer_id = "test_dsacm_complete_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Data Structure & Collection Management",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    pool.remove_executer(executer_id)


def test_TAFC():
    """测试类型和格式转换处理器的基本操作"""
    
    # 测试函数调用列表 - 涵盖所有类型和格式转换函数
    ground_truth = [
        # 基础类型转换
        "maxSubarraySum([-2, 1, -3, 4, -1, 2, 1, -5, 4])",
        "convert_reversed(12345)",
        "calculate_elastic_modulus(200000, 0.3)",
        "round_to_value(7.8, 5, 'nearest')",
        "convert_nanosecond_to_microsecond(5000)",
        "duration_to_string(3661)",
        "convert_to_HHMMSS(3661)",
        "convert_string_to_charmap('hello')",
        "convert_bin_to_dec('1010')",
        "almost_equal(5.0, 5.1, 0.2)",
        "scale_temperature_C_to_F(25)",
        "compute_md5('hello world')",
        "round_to_ceiling(4.3)",
        "multiply_without_star(7, 3)",
        "construct_service_name('cluster1', 'service1')",
        "convert_to_url_slug('Hello World Example')",
        "percentage_to_decimal(75)",
        "multiply_by_2(21)",
        "convert_positive_int_to_binary_string(10)",
        "serialize_base64_pickle_zlib({'key': 'value'})",
        "kmers('ATCGATCG', 3)",
        "convert_lists([[1, 2], [3, 4], [5, 6]])",
        "convert_radian_to_degree(1.57)",
        "type_checker('hello')",
        "gid2name(0)",
        "string_to_md5('hello world')",
        "largest_element_in_heap([1, 3, 6, 5, 2, 4])",
        "convert_decibel_to_linear(20)",
        "convert_arch('x86_64')",
        "ends_with_suffix('hello.txt', '.txt')",
        "add_two_integers(5, 3)",
        "convert_length_meters_to_feet(10.0)",
        "map_boolean_to_binary_representation(True)",
        "boolean_to_string(True)",
        "count_frequencies('hello')",
        "generate_char()",
        "convert_lossy('abc123def', 'X')",
        "round_to_specific_precision(3.14159, 2)",
        "remove_aeiou('Hello World')",
        "string_to_utf8_hex('hello')",
        "replace_substring_regex('hello world', 'world', 'universe', 1)",
        "fix_tex_maths('This is $ x + y $ a formula')",
        "convert_to_fixed_length_records('Hello world example text', 10)",
        "convert_to_twos_complement(-5)",
        "ascii_to_text([72, 101, 108, 108, 111])",
        "count_kmp('KMPKMPKMP')",
        "die_roll()",
        "convert_to_hms(3661)",
        "find_max_of_two_numbers(5, 3)",
        "convert_to_roman_numeral(42)",
        "special_formula(3.0, 4.0)",
        "midi_to_piano(60)",
        "compute_area(5.0, 3.0)",
        "round_to_multiple(7, 5)",
        "transform_to_tsv('name,age,city\\nJohn,25,NYC')",
        "extract_nested_data('hello')",
        "polygon(5, 6)",
        "extract_step_components('user.stepname.parameter')",
        "python_to_json({'name': 'John', 'age': 30})",
        "convert_binary_to_integer('1010')",
        "is_square_root(4, 16)",
        "calculate_stack_name('project/stack')",
        "replace_first_star('hello*world*test', 'X')",
        "str_to_unicode('hello')",
        "convert_to_mmhg(14.7)",
        "calculate_area(5, 3)",
        "int_to_rgba(0xFF5733AA)",
        "scale_to_zero_mean_and_unit_variance([1.0, 2.0, 3.0, 4.0, 5.0])",
        "product_of_vectors([1.0, 2.0, 3.0], [4.0, 5.0, 6.0])",
        "grid_location_to_index(5, 7)",
        "normalise_coordinates(3.0, 7.0)",
        "convert_strings_to_integers(['1', '2', '3', 'invalid'])",
        "harmonic_mean([2.0, 4.0, 8.0])",
        "add_suffix_to_filename('document.pdf', 'backup')",
        "align_left('hello', 10)",
        "encode_32bit_int(0x12345)",
        "bytes_to_binary([65, 66, 67])",
        "kelvin_to_fahrenheit_celsius(273.15)",
        "swap_left_right([1, 2, 3, 4, 5, 6])",
        "max_dist_from_x_axis(2.0, 3.0)",
        "convert_metric_to_dbm(100.0)",
        "is_all_even([2, 4, 6, 8])",
        "convert_bits(10)",
        "generate_numpy_boilerplate('data', 'float64', (10, 5))",
        "convert_seconds_to_formatted_string(3661)",
        "encode_ascii('ABC')",
        "sentence_to_words('Hello, world! How are you?')",
        "is_alphabetically_sorted(['apple', 'banana', 'cherry'])",
        "camel_to_snake('HelloWorldExample')",
        "replace_dogs_with_cats('I have a dog and dogs')",
        "round_to_bin_edge(7.3, [5.0, 10.0, 15.0])",
        "bit_length(15)"
    ]
    
    pool = ExecuterPool()
    executer_id = "test_tafc_complete_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Type & Format Conversion",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    pool.remove_executer(executer_id)


def test_SM():
    """测试字符串操作的基本操作"""
    
    # 测试函数调用列表 - 涵盖所有字符串操作函数
    ground_truth = [
        # 基础字符串操作
        "find_dict_max({1: 10.5, 2: 20.3, 3: 15.7})",
        "format_string_with_padding('hello', 10)",
        "elementwise_division([10, 20, 30], [2, 4, 5])",
        "max_len_substring_same_char('aaabbbcccc')",
        "extract_digits_from_string('abc123def456')",
        "replace_non_printable_characters('hello\\tworld\\ntest')",
        "repeat_str(3, 'abc')",
        "convert_to_opposite_case('Hello World')",
        "reduce_whitespace('hello    world   test')",
        "split_string_by_delimiter('apple,banana,cherry', ',')",
        "madlib_transformer('I love _____ and _____', ['cats', 'dogs'])",
        "string_replace('The cat is happy', 'cat', 'dog')",
        "image_filename(123, 'photo', 'png')",
        "hash_string_using_md5('hello world')",
        "replace_plus_with_plus('a+b+c')",
        "quote_string('hello world')",
        "calculate_concentration(50.0, 10.0)",
        "time_format(3661.5)",
        "capitalize_first_letter_of_every_word('hello world test')",
        "is_homogeneous([1, 2, 3, 4])",
        "generate_permutation_list(3)",
        "output_string_formatted(['apple', 'banana', 'cherry'])",
        "integer_list_to_string([1, 2, 3, 4, 5])",
        "normalize_string('Hello World! 123')",
        "generate_random_unique_string()",
        "format_camel_case('hello world example')",
        "text_center(['hello', 'world'])",
        "format_directory('/home/user/documents')",
        "reverse_line_by_word('hello world test')",
        "date_format('2023-12-25')",
        "count_differences('hello', 'hallo')",
        "generate_random_string_of_length(8)",
        "split_and_title('hello world example')",
        "most_common_word('the cat and the dog and the cat')",
        "calculate_with_exponentiation(2.0, 3.0)",
        "scale_string('7.5')",
        "split_on_camel_case('HelloWorldExample')",
        "first_occurrence_index('hello world', 'world')",
        "count_bits(15)",
        "apply_camel_case('hello world example')",
        "assign_color(7)",
        "first_non_empty_string(['', 'hello', 'world'])",
        "do_something_special('hello world')",
        "remove_control_chars_and_pad('hello\\tworld')",
        "duplicate_string('abc')",
        "group_by_first_char(['apple', 'banana', 'cherry', 'apricot'])",
        "sort_by_len_and_lex(['cat', 'a', 'dog', 'elephant', 'by'])",
        "convert_to_format(['apple', 'banana', 'cherry'])",
        "split_string_by_pattern('hello,world;test', '[,;]')",
        "generate_integer_string(42)",
        "altered_string('hello world')",
        "simplify_string_replace('hello world', 'l', 'x')",
        "is_hashable('hello')",
        "get_euro_date('12/25/2023')",
        "pad_string_left('hello', 10)",
        "modified_string('John')",
        "hmac_sha256('message', 'secret')",
        "format_pretty_time(3661)",
        "split_str_custom('apple,banana,cherry', ',')",
        "multiply_string('abc', 3)",
        "hex_sha256('hello world')",
        "strip_and_replace_spaces('  hello   world  ')",
        "add_commas_to_string('hello world')",
        "csv_format(['name', 'age,years', 'location'])",
        "count_letters_and_digits('Hello123World!')",
        "random_string(8)",
        "shift_letters('abc')",
        "intersects([(1, 3), (2, 4), (5, 7)])",
        "hex_str(255)",
        "cut_string('The quick brown fox jumps over the lazy dog', 20)",
        "replace_consecutive_whitespace('hello    world   test')",
        "random_alphanumeric_string(10)",
        "chunked('abcdefghij', 3)"
    ]
    
    pool = ExecuterPool()
    executer_id = "test_sm_complete_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="String Manipulation",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    pool.remove_executer(executer_id)


def test_GAC():
    """测试生成和创建的基本操作"""
    
    # 测试函数调用列表 - 涵盖所有生成和创建操作函数
    ground_truth = [
        # 基础生成函数
        "generate_subsets([1, 2])",
        "sanitize('Hello@World! 123')",
        "add_1([1, 2, 3, 4, 5])",
        "generate_method_name(['get', 'user', 'name'])",
        "escape_reserved_keywords('class')",
        "generate_random_index([1, 2, 3, 4, 5])",
        "sum_of_arithmetic_series(1, 2, 5)",
        "generate_doc_id('user123', 'document.pdf')",
        "concatenate_with_space('Hello', 'World')",
        "complement_dna_sequence('ATCG')",
        "generate_pair_of_numbers(12345)",
        "generate_random_phrase()",
        "replace_is_with_isnt('This is a test')",
        "generate_css_color('FF5733')",
        "create_list_of_duplicates('A', 3)",
        "count_empty_strings(['hello', '', 'world', ''])",
        "generate_random_integer(100)",
        "sum_less_than_n(5, [1, 2, 3, 6, 7])",
        "generate_ns_uuid('test', 'example')",
        "tokenize_line('hello world test')",
        "generate_captcha()",
        "replace_prefix('hello_world', 'hello', 'hi')",
        "extract_step_components('user.stepname.parameter')",
        "generate_random_features({'color': ['red', 'blue'], 'size': ['small', 'large']})",
        "generate_greeting('en', 'John')",
        "swap_first_last_characters('hello')",
        "generate_fibonacci_numbers(5)",
        "convert_list_to_string([1, 2, 3, 4, 5])",
        "enclose('test string')",
        "generate_sha256_hash('hello world')",
        "extract_environment('app.production')",
        "generate_colors(5)",
        "combine_and_format_string_list(['apple', 'banana', 'cherry'])",
        "generate_hyperlink('Google', 'https://www.google.com')",
        "remove_trailing_slash('https://example.com/')",
        "reverse_vowels('hello')",
        "create_md5_hash('test', 'salt123')",
        "convert_to_url_path('Hello World/Test')",
        "make_lists([1, 2, 3, 4, 5, 6, 7], 3)",
        "generate_bit_patterns(3)",
        "concatenate_one_by_one('hello')",
        "generate_frequency_table([1.0, 2.0, 1.0, 3.0, 2.0])",
        "top_three([1, 5, 3, 9, 2, 8, 4])",
        "generate_passwords(8, 3)",
        "collapse_duplicate_characters('aaabbbccc')",
        "calculate_impact_factor([10, 15, 20, 5])",
        "generate_powers_of_two(100)",
        "create_identity_matrix(3)",
        "find_max_for_each_row([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])",
        "generate_six_digit_id()",
        "replace_dog_with_cat('I have a dog')",
        "generate_bin_nums(5, 4)",
        "search_name(['Alice', 'Bob', 'Charlie'], 'Bob')",
        "sleep_and_return([1, 2, 3], 0.1)",
        "create_database_key('abc')",
        "non_whitespace_substrings('hello world test')",
        "generate_names('user', 3)",
        "remove_dups([1, 2, 3, 2, 4, 3, 5])",
        "dict_to_list_of_dicts({'a': 1, 'b': 2, 'c': 3})",
        "generate_slack_message([{'type': 'meeting', 'title': 'Daily Standup', 'description': 'Team meeting', 'url': 'https://zoom.us/123'}])",
        "stat([1.0, 2.0, 3.0, 4.0, 5.0])",
        "generate_label('PREFIX::LABEL::SUFFIX', 'test')"
    ]
    
    pool = ExecuterPool()
    executer_id = "test_gac_complete_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Generation & Creation",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    pool.remove_executer(executer_id)


def test_NAMO():
    """测试数值和数学操作的基本操作"""
    
    # 测试函数调用列表 - 涵盖所有数值和数学操作函数
    ground_truth = [
        # 基础数学运算
        "math_sqrt(16)",
        "add_leading_zeros('5')",
        "generate_power_of_two_list(5)",
        "exclude_product([1, 2, 3, 4])",
        "validate_and_sum([1, 2.5, 'hello', 3])",
        "sqrt(9)",
        "ascii_to_integer_list('ABC')",
        "largest_contiguous_subarray_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4])",
        "number_of_gates(4)",
        "divide_int(10, 3)",
        "index_of_min([3, 1, 4, 1, 5])",
        "evaluate_instruction(5, 4)",
        "sum_less_than_n(5, [1, 2, 3, 6, 7])",
        "is_near_abs(5.0, 5.2, 0.3)",
        "factorial_with_int_division(5)",
        "format_salary('USD', 50000, 'comma')",
        "compute_cumulative_sum([1.0, 2.0, 3.0, 4.0])",
        "convert_to_printable_str([1, 2.5, 'hello'])",
        "recursive_sum_limit_safe(10)",
        "permutation(5, 3)",
        "schur_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0])",
        "my_int('123')",
        "divide_without_div_operator(10, 3)",
        "sum_of_consecutive_numbers(5)",
        "max_minus_min([1.0, 5.0, 3.0, 9.0, 2.0])",
        "compare_variables(5, 3)",
        "extend_num(3.5, 2.7)",
        "mod_range(-7, 5)",
        "int_div(10, 3)",
        "add_one_if_int(5)",
        "interleave_sequences([1, 3, 5], [2, 4, 6])",
        "calculate_error(10.0, 8.5)",
        "format_percentage(0.75)",
        "best_round(15)",
        "time_format_convert_d2h(3661)",
        "random_floats(3, 1.0, 10.0)",
        "sum_if_int([1, 2.5, 'hello', 3])",
        "convert_number_to_string(1000)",
        "bitwise_left_rotation(5, 2)",
        "format_float_as_percentage(0.75, 1)",
        "calc_dot_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0])",
        "is_positive(5)",
        "pad_buffer([1, 2, 3, 4, 5], 3)",
        "search_min_max([1.0, 5.0, 3.0, 9.0, 2.0])",
        "remove_non_alpha('Hello123World!')",
        "dot_product_3d_vectors([1.0, 2.0, 3.0], [4.0, 5.0, 6.0])",
        "multiply_without_star(7, 3)",
        "int_factorial(5)",
        "max_number(5.0, 3.0)",
        "min_max_scale([1.0, 2.0, 3.0, 4.0, 5.0])",
        "len_customized([1, 2, 3, 4, 5])"
    ]
    
    pool = ExecuterPool()
    executer_id = "test_namo_complete_001"
    
    pool.add_executer(
        id=executer_id,
        executer_name="Numeric & Mathematical Operations",
        initial_config={}
    )
    
    results = pool.execute_func(executer_id, ground_truth)
    
    for i, result in enumerate(results):
        print(f"{ground_truth[i]} -> {result}")
    
    pool.remove_executer(executer_id)


if __name__ == "__main__":
    print("开始执行所有nestful处理器测试...")
    
    try:
        # test_DSACM()
        print("\n" + "="*50 + "\n")
        
        test_TAFC()
        print("\n" + "="*50 + "\n")
        
        # test_SM()
        print("\n" + "="*50 + "\n")
        
        # test_GAC()
        print("\n" + "="*50 + "\n")
        
        # test_NAMO()
        print("\n" + "="*50 + "\n")
        
        print("所有测试通过!")
        
    except Exception as e:
        print(f"测试失败: {str(e)}")
        raise
