# api/views.py

from django.contrib.auth import authenticate
from rest_framework.decorators import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status, generics
from .models import Order, OrderItem, Payment
from .serializers import OrderSerializer, OrderListSerializer, OrderItemUpdateSerializer, PaymentSerializer
from .functions import get_tokens_for_user
from rest_framework_simplejwt.tokens import RefreshToken


class LoginView(APIView):
    def post(self, request, *args, **kwargs):
        try:
            username = request.data.get('username')
            password = request.data.get('password')

            user = authenticate(request, username=username, password=password)
            if user is not None:
                tokens = get_tokens_for_user(user)  
                return Response({'message': 'Login successful', 'tokens': tokens}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
            
        except Exception as e:
            return Response({'message': 'An error occurred', 'response':str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class LogoutView(APIView):

    def post(self, request, *args, **kwargs):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({'message': 'Logout successful.'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Refresh token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'message': 'An error occurred', 'response':str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class OrderListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Order.objects.filter(parent_order__isnull=True)

    def get(self, request, *args, **kwargs):
        try:
            limit = int(request.query_params.get('limit', 10))
            offset = int(request.query_params.get('offset', 0))
            total_records = self.get_queryset().count()
            start = limit * offset
            end = start + limit
            orders = self.get_queryset().order_by('-created_at')[start:end]
            serializer = OrderListSerializer(orders, many=True)
            response_data = {
                "total_count": total_records,  
                "orders": serializer.data
            }
            return Response({"message":"Order list fetched", "response":response_data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request, *args, **kwargs):
        try:
            serializer = OrderSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            order = serializer.save()
            order_data = OrderSerializer(order).data
            return Response({"message": "Order created successfully", "response": order_data}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"message":"An error occurred", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
class OrderUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        try:
            parent_order_id = kwargs.get('parent_order_id')
            order_id = kwargs.get('order_id')
            parent_order = Order.objects.get(id=parent_order_id)
            order_item = OrderItem.objects.get(id=order_id, order=parent_order)  
        
            serializer = OrderItemUpdateSerializer(order_item, data=request.data, partial=True)
            if serializer.is_valid():
                updated_order_item = serializer.save()
                data = OrderItemUpdateSerializer(updated_order_item).data
                return Response({"message":"Order stages updated", "response":data}, status=status.HTTP_200_OK)
            return Response({"message":"Requested data is not valid", "response":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            Response({"message":"An error occurred", "error":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class PaymentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            order_id = kwargs.get('order_id')
            try:
                order = Order.objects.get(id=order_id)
            except Order.DoesNotExist:
                return Response({"message": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            advance_payment = request.data.get("advance_payment", 0)
            pending_payment = request.data.get("pending_payment", 0)

            payment = Payment.objects.create(
                order=order,
                advance_payment=advance_payment,
                pending_payment=pending_payment
            )

            return Response({"message":"Payment created for order", "response":PaymentSerializer(payment).data}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({"message":"An error occurred", "response":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def get(self, request, *args, **kwargs):
        try:
            order_id = kwargs.get('order_id')
            try:
                order = Order.objects.get(id=order_id)
            except Order.DoesNotExist:
                return Response({"message": "Order not found"}, status=status.HTTP_404_NOT_FOUND)
            
            payments = order.payments.all()
            data = PaymentSerializer(payments, many=True).data
            return Response({"message":"Payment List fetched", "response":data}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({"message":"An error occurred", "response":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class UpdatePaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        try:
            payment_id = kwargs.get('payment_id')
            try:
                payment = Payment.objects.get(id=payment_id)
            except Payment.DoesNotExist:
                return Response({"message": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
            
            advance_payment = request.data.get("advance_payment", payment.advance_payment)
            pending_payment = request.data.get("pending_payment", payment.pending_payment)

            payment.advance_payment = advance_payment
            payment.pending_payment = pending_payment
            payment.save()

            return Response({"message":"Payment updated for order", "response":PaymentSerializer(payment).data}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({"message":"An error occurred", "response":str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



   
