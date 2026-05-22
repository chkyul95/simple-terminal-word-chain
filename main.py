import random
import time

def pause():
    input("계속하려면 엔터 키를 누르십시오...")



# 매번 인라인으로 비교하려니까 너무 헷갈려서 bool 반환 함수 분리
def areRelated(initials, end_char_of_previous, start_char_of_next):
    return (initials.get(end_char_of_previous) == start_char_of_next)

# dictinoary 역순 탐색 (value로 모든 key 검색)
def searchKeys(dict_to_be_searched, target_value):
    keys = []
    for key, value in dict_to_be_searched.items():
        if value == target_value:
            keys.append(key)
    return keys

# game 함수가 너무 길어져서 로직 분리
def checkIfHanbangIsAvailable(hanbang_list, initials, player_char):
    candidates = []
    for word in hanbang_list:
        if word[0] == player_char or areRelated(initials, player_char, word[0]):
            candidates.append(word)
    if len(candidates) != 0:
        return random.choice(candidates)
    return None

def isHangulorSpace(string):
    for char in string:
        if char < '가' or char > '힣' or char == ' ':
            return False
    return True


def main_menu(currentState, isRunning):
    print("================================\n")
    print("           끝 말 잇 기\n")
    print("================================\n\n")
    print("1. 게임 시작")
    print("2. 도움말")
    print("3. 게임 종료")
    ans = input("\n\n번호 입력:\n>>> ")
    if ans == "1":
        currentState = "PLAYING"
    elif ans == "2":
        currentState = "HELP"
    elif ans == "3":
        isRunning = False
    else:
        print("잘못된 입력입니다.")
        time.sleep(2)
        print("\n\n")
    
    return currentState, isRunning # Python에서 int랑 bool 변수를 함수에 인자로 넘길 때 참조가 안 된대서 함수 내에서 변경된 값을 반환하는 방식 채택

def game(currentState):
    
    # --------------------- 초기 설정 --------------------


    
    regular_words = [] # 일반 단어 리스트
    hanbang_words = [] # 한방단어 리스트
    initials = dict() # 두음법칙 적용 전 -> 적용 후 탐색을 위한 dictionary
    # initials_backwards = dict() <----- initials의 value에 중복되는 문자가 있어서 폐기

    # NGD(NoGaDa) 대신 2차원 리스트 만들어놓고 반복문 돌리는 스킬
    files_and_lists = [[regular_words, "./regular.txt"], [hanbang_words, "./hanbang.txt"]]

    for target_list, target_file in files_and_lists:
        try:
            with open(target_file, "r", encoding="utf-8") as f:
                for line in f:
                    target_list.append(line.strip('\n')) # 개행 문자 제거. 원래 문자열 슬라이싱(line[:-1]) 썼는데 텍스트 파일 마지막 행에 개행 문자가 없으면 문제가 생겨서 strip() 메소드로 변경
        except FileNotFoundError:
            print(f"파일을 찾을 수 없습니다. (파일명: {target_file})")
        except Exception as e:
            print(f"파일 접근 중 에러 발생: {e}")

    try:
        with open("./initial.txt", "r", encoding="utf-8") as f:
            for line in f:
                before, after = line.split('-')
                initials[before] = after.strip('\n') # 개행 문자 제거 2222
    except FileNotFoundError:
        print(f"파일을 찾을 수 없습니다. (파일명: \"./initial.txt\")")
    except Exception as e:
        print(f"파일 접근 중 에러 발생: {e}")

    used_words = set() # 사용한 단어 set (게임 중 단어 중복 사용 방지)

    turns = 0 # 턴 수
    winner = "None" # 우승자
    isGameOver = False # 게임 오버 판별용 bool 변수

    # 한방단어가 존재하는 글자를 기피하는 로직을 구현하기 위한 set (원래 처음에 리스트로 만들려다가 set으로 고침)
    chars_to_be_avoided = set()
    for word in hanbang_words:
        chars_to_be_avoided.add(word[0])
        for char in searchKeys(initials, word[0]):
            chars_to_be_avoided.add(char)

    # for initial_from, initial_to in initials.items():
        # if areRelated(initials, initial_from, initial_to) and initial_to in chars_to_be_avoided:
            # chars_to_be_avoided.append(initial_from)



    # ------------- 본격 게임 시작 -------------


    
    # 턴은 컴퓨터가 스타트
    computer_word = ""
    while (computer_word == "" or computer_word[-1] in chars_to_be_avoided):
        computer_word = random.choice(regular_words)

    if computer_word[-1] in initials:
        char_to = initials[computer_word[-1]]
        print(f"\n\n[컴퓨터] {computer_word} ({char_to})")
    else:
        print(f"\n\n[컴퓨터] {computer_word}")
    used_words.add(computer_word.replace(" ", ""))
    
    while not isGameOver:
        turns += 1
        player_word = ""

        # 입력값 검증
        inputIsValid = False
        while (not inputIsValid):
            player_word = input("[플레이어] ")
            if player_word == "":
                continue
            if player_word in used_words:
                print("사용한 단어입니다.")
                continue
            if (player_word[0] != computer_word[-1]):
                if not areRelated(initials, computer_word[-1], player_word[0]): # 두음법칙에도 해당하지 않으면 잘못된 입력
                    print("시작 글자가 잘못되었습니다.")
                    continue
            if not isHangulorSpace(player_word):
                print("잘못된 입력입니다.")
                continue
            inputIsValid = True
        used_words.add(player_word)
        
        # 한방단어 탐색
        hanbang_word = checkIfHanbangIsAvailable(hanbang_words, initials, player_word[-1])
        if hanbang_word != None:
            print(f"[컴퓨터] {hanbang_word}")
            winner = "COMPUTER"
            isGameOver = True
            break
        
        # 밑에서 차집합 연산을 쓰기 위한 빅픽쳐(?)로 set 사용...
        available_words = set()
        for regular_word in regular_words:
            if ((regular_word[0] == player_word[-1]) or areRelated(initials, player_word[-1], regular_word[0])) and (regular_word not in used_words):
                available_words.add(regular_word.replace(" ", ""))

        if len(available_words) == 0:
            winner = "PLAYER"
            isGameOver = True
            break

        # 다음 턴에 플레이어가 시전할 수 있는 한방단어가 존재하는 단어들 기피
        words_to_be_avoided = set()
        for word in available_words:
            if word[-1] in chars_to_be_avoided:
                words_to_be_avoided.add(word)

        word_candidates = available_words - words_to_be_avoided # 리스트 순회를 안 돌아도 돼요!!
        if len(word_candidates) == 0:
            word_candidates = available_words
        
        computer_word = random.choice(list(word_candidates)) # random.choice()는 set 자료형과 호환 안 됨

        print(f"[컴퓨터] {computer_word}")

        used_words.add(computer_word.replace(" ", ""))

    print("\n당신은 졌습니다.") if winner == "COMPUTER" else print("\n당신은 이겼습니다!!") # 삼항연산자 스킬
    print(f"{turns}턴 만에 게임이 종료되었습니다.\n\n")
    pause()
    currentState = "MENU"
    return currentState

def show_help(currentState):
    
    help_text = """
이 게임은 컴퓨터를 상대로 끝말잇기를 하는 게임입니다.

첫 턴은 컴퓨터가 시작합니다. 플레이어가 입력하는 단어는 '가'~'힣' 사이의 한글(띄어쓰기 허용)로 구성되어야 합니다. 국어사전의 모든 단어를 수록하지 못한 관계로 플레이어가 입력한 단어가 실제로 존재하는 단어인지 확인은... 안 합니다.

매 게임이 시작될 때마다 프로그램 실행 경로와 동일한 디렉토리에 저장된 3개의 텍스트 파일을 읽어들여 단어 목록을 갱신합니다.

hanbang.txt에는 한방단어가 저장됩니다. 예를 들어 컴퓨터가 '치읓'이라고 말했다면 '읓'으로 시작하는 한국어 단어가 없으므로 게임은 종료됩니다. 수정되지 않은 초기 파일에는 총 182개의 한방단어가 들어 있습니다.
regular.txt에는 한방단어가 아닌 단어들이 저장됩니다. 수정되지 않은 초기 파일에는 총 4429단어가 수록되어 있습니다. 네이버 사전(오픈사전 제외; 표준국어대사전, 고려대 한국어대사전, 우리말샘)에 등재된 단어 중 명사인 단어들을 실었습니다.
hanbang.txt와 regular.txt는 자유롭게 수정할 수 있습니다.

initial.txt에는 두음법칙이 적용되는 글자들이 저장됩니다. 각 행은 "[두음법칙 적용 전 글자]-[두음법칙 적용 후 글자]"의 형식으로 작성됩니다. 두 글자는 반드시 하이픈으로 구분되어야 하며, 비어 있는 행이 있으면 안 됩니다.
수정되지 않은 초기 파일에는 두음법칙이 적용되는 한자를 가진 글자 55자만 포함되어 있습니다. 파일을 수정하여 '룰', 릴'과 같이 한자가 존재하지 않는 글자에도 두음법칙을 적용할 수 있습니다.
단, 두음법칙 파일을 수정할 경우 한방단어 리스트(hanbang.txt)도 함께 수정해야 합니다. 가령 '릇-늣'을 추가했다면 수동으로 hanbang.txt에서 '릇'으로 끝나는 단어를 모두 찾아 수동으로 regular.txt로 옮겨 주어야 합니다.

텍스트 파일들은 모두 UTF-8 인코딩으로 작성되어 있어야 합니다.
            """
    print(help_text)
    print()
    pause()
    currentState = "MENU"
    return currentState

currentState = "MENU"
isRunning = True

while isRunning:
    if currentState == "MENU":
        currentState, isRunning = main_menu(currentState, isRunning)
    if currentState == "HELP":
        currentState = show_help(currentState)
    if currentState == "PLAYING":
        currentState = game(currentState)
