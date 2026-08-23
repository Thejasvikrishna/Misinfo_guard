from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Claim
from .serializers import ClaimSerializer
from .tasks import process_claim_pipeline
from django.shortcuts import render
from rest_framework.decorators import api_view,action


@api_view(['POST'])
def submit_feedback(request, claim_id):
    try:
        claim = Claim.objects.get(id=claim_id)
        # Expecting {'feedback': true} or {'feedback': false}
        claim.is_correct = request.data.get('feedback')
        claim.save()
        return Response({"status": "Feedback recorded"})
    except Claim.DoesNotExist:
        return Response({"error": "Claim not found"}, status=404)
def home(request):
    return render(request, 'verifier/index.html')
class ClaimViewSet(viewsets.ModelViewSet):
    queryset = Claim.objects.all()
    serializer_class = ClaimSerializer

    # THE FIX: This decorator registers the /feedback/ endpoint
    @action(detail=True, methods=['post'], url_path='feedback')
    def feedback(self, request, pk=None):
        """
        Custom action to record user feedback on a specific claim.
        Accessed via POST /api/v1/claims/<id>/feedback/
        """
        try:
            # detail=True automatically gives us the 'pk' from the URL
            claim = self.get_object() 
            
            # Extract 'is_correct' from the POST body
            feedback_value = request.data.get('is_correct')
            
            if feedback_value is None:
                return Response(
                    {"error": "Field 'is_correct' is required."}, 
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Update the model instance
            claim.is_correct = bool(feedback_value)
            claim.save()

            return Response({
                "status": "Feedback recorded successfully",
                "claim_id": claim.id,
                "is_correct": claim.is_correct
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def perform_create(self, serializer):
        claim = serializer.save()
        # Trigger async pipeline
        process_claim_pipeline.delay(claim.id)