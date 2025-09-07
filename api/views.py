from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from api.models import Gift, SovgaOlganlar, Users
from rest_framework.response import Response
from rest_framework import status
from api.serializer import *

from aiogram import Bot
from aiogram.client.bot import DefaultBotProperties
import asyncio
from core import settings

class UserApi(APIView):
    def get(self, request, pk):
        try:
            user = Users.objects.get(pk=pk)
            data = {
                "id": user.pk,
                "user_id": user.user_id,
                "rotations": user.rotations
            }
            return Response({
                "status": "success",
                "data": data
            }, status=status.HTTP_200_OK)
        except Users.DoesNotExist:
            return Response({
                "status": "error",
                "message": "Foydalanuvchi topilmadi"
            }, status=status.HTTP_404_NOT_FOUND)

class GiftsApi(ListAPIView):
    queryset = Gift.objects.all()
    serializer_class = GiftsSerializer

class SovgaOlganApi(ListAPIView):
    queryset = SovgaOlganlar.objects.all()
    serializer_class = SovgaOlganSer

class SovgaOlganlarApi(APIView):
    VALID_TOKEN = "CRzmThLzz0OOuT5I7Q4sqlQqzDggBr23vQ3LoL12Y1xuoGmMF50dbYhtugyZ4VbqOTaTpVEcG0dtCBtKXMEUX3fcGIR4s722eBeQPrUUGWi5vp5hVB9WDKwEuuI3s3xd002f88d11AkfodtOmQXuPwvPgJahsOaCAsvPP6Kgid5hYbY9qHilq1LttxjgaKZRlCfxAYvUA7ca8U4r2ZVeG0P2T8DdvxCSPMl8JKUYvSItzzO7JfXvugBxPmV5JqYKg1gI9IheWUylvqWaFLFp53RtpFwe2F0wcqtvH02X7rHe"

    async def send_telegram_message(self, message, uid):
        from bot.main import bot
        await bot.send_message(chat_id=uid, text=message)
        await bot.session.close()

    def post(self, request):
        # Tokenni tekshirish
        token = request.data.get("token")
        if token != self.VALID_TOKEN:
            return Response({
                "status": "error",
                "message": "Noto'g'ri token"
            }, status=status.HTTP_403_FORBIDDEN)

        serializer = SovgaOlganlarSerializer(data=request.data)
        print(request.data)
        if serializer.is_valid():
            instance = serializer.save()
            gift = Gift.objects.get(id=instance.gift.id)
            user = Users.objects.get(id=instance.user.id)

            if user.rotations > 0:
                user.rotations -= 1
                user.save()
            else:
                return Response({
                    "status": "error",
                    "message": "Sizda aylanishlar soni tugagan."
                }, status=status.HTTP_400_BAD_REQUEST)

            message = (
                f"<b>🎁 Siz omad charxini aylantirdingiz va sizga tushgan sovg'a {gift.name}.</b>"
            )

            asyncio.run(self.send_telegram_message(message, uid=user.user_id))

            return Response({
                "status": "success",
                "data": serializer.data,
                "rotations_left": user.rotations
            }, status=status.HTTP_201_CREATED)

        return Response({
            "status": "error",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

