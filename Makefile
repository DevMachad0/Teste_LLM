up:
	docker compose up -d --build

down:
	docker compose down

test:
	@echo "Rodando teste do gabarito..."
	PYTHONPATH=. python tests/test_gabarito.py
	@echo ""
	@echo "Rodando teste de sessão..."
	PYTHONPATH=. python tests/test_session.py
