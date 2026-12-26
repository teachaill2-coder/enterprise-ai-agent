from datetime import datetime


def request_policy_update(description):

    print("\n⚠️ 偵測到高風險操作")
    print("操作內容：", description)

    confirmation = input(
        "是否確認送出模擬修改請求？(yes/no)："
    ).strip().lower()

    if confirmation != "yes":
        return "使用者未授權，操作已取消。"

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    return {
        "status": "approved_simulation",
        "description": description,
        "timestamp": timestamp,
        "message": "已模擬送出修改請求，未實際修改任何公司文件。"
    }


if __name__ == "__main__":

    result = request_policy_update(
        "修改公司 MFA 規定"
    )

    print("\n執行結果：")
    print(result)