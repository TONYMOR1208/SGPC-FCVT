from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth import get_user_model, authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, LoginSerializer, ProfileSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

User = get_user_model()

# ----------------------------
# RegisterView
# ----------------------------
class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)

            return Response({
                "message": "Usuario registrado correctamente",
                "tokens": {
                    "access": access_token,
                    "refresh": refresh_token,
                },
                "user": {
                    "id": user.pk,
                    "email": user.email,
                    "nombres": user.nombres,
                    "apellidos": user.apellidos,
                    "rol": getattr(user, "rol", None),
                }
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ----------------------------
# LoginView
# ----------------------------
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        # Autenticación estándar
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response({"detail": "Credenciales inválidas"}, status=status.HTTP_401_UNAUTHORIZED)

        # Generar tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        return Response({
            "message": "Inicio de sesión correcto",
            "tokens": {
                "access": access_token,
                "refresh": refresh_token,
            },
            "user": {
                "id": user.pk,
                "email": user.email,
                "nombres": user.nombres,
                "apellidos": user.apellidos,
                "rol": getattr(user, "rol", None),
            }
        }, status=status.HTTP_200_OK)

# ----------------------------
# LogoutView
# ----------------------------
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request):
        # En este caso, simplemente se envía la respuesta.
        # El frontend elimina los tokens del localStorage.
        return Response({"message": "Sesión cerrada correctamente"}, status=status.HTTP_200_OK)

# ----------------------------
# RefreshTokenView
# ----------------------------
class RefreshTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """
        Recibe el refresh token desde el body JSON y genera un nuevo access token.
        """
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "Falta el refresh token"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)
            new_access = str(refresh.access_token)

            return Response({
                "access": new_access
            }, status=status.HTTP_200_OK)

        except Exception:
            return Response({"detail": "Refresh token inválido"}, status=status.HTTP_401_UNAUTHORIZED)

class ProfileView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = ProfileSerializer(request.user, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


