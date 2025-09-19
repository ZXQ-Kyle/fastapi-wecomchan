from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import os
import json
from send import send_to_wecom, send_to_wecom_image, send_to_wecom_markdown

app = FastAPI(
    title="WeCom Message API", description="API for sending messages to WeCom"
)

# 从环境变量获取企业微信配置
WECOM_CID = os.getenv("WECOM_CID",'')
WECOM_SECRET = os.getenv("WECOM_SECRET",'')
WECOM_AID = os.getenv("WECOM_AID",'')
SENDKEY = os.getenv("SENDKEY",'')


class SendRequest(BaseModel):
    msg: str
    msg_type: str
    touid: str = "@all"
    sendkey: str = None


@app.get("/wecomchan", tags=["Message"])
def send_get(
    msg: str = Query(..., description="消息内容"),
    msg_type: str = Query(..., description="消息类型: text, image, markdown"),
    touid: str = Query("@all", description="接收者ID，默认为@all"),
    sendkey: str = Query(None, description="可选的独立密钥"),
):
    return send_message(msg, msg_type, touid, sendkey)


@app.post("/wecomchan", tags=["Message"])
def send_post(request: SendRequest):
    return send_message(request.msg, request.msg_type, request.touid, request.sendkey)


def send_message(text: str, type: str, touid: str, sendkey: str = None):
    # 验证必要的环境变量
    if not all([WECOM_CID, WECOM_SECRET, WECOM_AID]):
        raise HTTPException(
            status_code=500, detail="企业微信配置不完整，请检查环境变量"
        )
    if sendkey != SENDKEY:
        raise HTTPException(status_code=401, detail="发送密钥错误")

    # 根据消息类型调用相应的发送函数
    try:
        if type.lower() == "text":
            result = send_to_wecom(text, WECOM_CID, WECOM_AID, WECOM_SECRET, touid)
        elif type.lower() == "image":
            result = send_to_wecom_image(
                text, WECOM_CID, WECOM_AID, WECOM_SECRET, touid
            )
        elif type.lower() == "markdown":
            result = send_to_wecom_markdown(
                text, WECOM_CID, WECOM_AID, WECOM_SECRET, touid
            )
        else:
            raise HTTPException(
                status_code=400, detail="不支持的消息类型，请使用text、image或markdown"
            )

        # 解析结果
        if result and isinstance(result, bytes):
            result_dict = json.loads(result.decode("utf-8"))
            if result_dict.get("errcode") == 0:
                return {
                    "status": "success",
                    "message": "消息发送成功",
                    "data": result_dict,
                }
            else:
                return {
                    "status": "error",
                    "message": "消息发送失败",
                    "error": result_dict,
                }
        elif result:
            return {"status": "success", "message": "消息发送成功"}
        else:
            raise HTTPException(status_code=500, detail="消息发送失败")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"发送过程中发生错误: {str(e)}")


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    # 配置Uvicorn参数            "workers": os.cpu_count() * 2 + 1,  # 基于CPU核心数自动调整
    import uvicorn
    uvicorn.run(
        app="main:app",  # 应用入口
        host="0.0.0.0",  # 允许外部访问
        port=5073,  # 端口号
        reload=True,  # 开发模式自动重载
        workers=1,  # 工作进程数
        log_level="info",  # 日志级别
        timeout_keep_alive=5,  # 保持连接超时时间
    )