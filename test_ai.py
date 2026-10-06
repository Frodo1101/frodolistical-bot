from bot import Assistant, load_config
if __name__ == '__main__':
    try:
        a = Assistant(load_config())
        print(a.generate([{'role': 'user', 'content': 'Hello'}]))
    except RuntimeError as e:
        print(str(e))
    except Exception as e:
        print('Test failed:', type(e).__name__)
