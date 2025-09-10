import re
import textwrap

def limpar_cpf(cpf: str) -> str:
    # Mantém apenas dígitos
    return re.sub(r"\D", "", cpf)

def is_cpf_valido(cpf: str) -> bool:
    """
    Valida CPF:
    - Mantém apenas dígitos
    - Deve ter 11 dígitos
    - Rejeita sequências repetidas (ex.: 00000000000, 11111111111 ...)
    - Confere os 2 dígitos verificadores pelos pesos decrescentes
    """
    cpf = limpar_cpf(cpf)


    if len(cpf) != 11:
        return False

    if cpf == cpf * 11:
        return False

    def calc_dv(numeros: str, peso_inicial: int) -> int:
        soma = sum(int(d) * p for d, p in zip(numeros, range(peso_inicial, 1, -1)))
        resto = soma % 11
        dv = 0 if resto < 2 else 11 - resto
        return dv

    dv1 = calc_dv(cpf[:9], 10)
    dv2 = calc_dv(cpf[:9] + str(dv1), 11)

    return cpf[-2:] == f"{dv1}{dv2}"

def menu():
    menu = """\n
        ***************** MENU ******************
        [d]\tDepositar (requer CPF e conta)
        [s]\tSacar (requer CPF e conta)
        [e]\tExtrato (requer CPF e conta)
        [nc]\tNova Conta (vincular a CPF existente)
        [lc]\tListar Contas por CPF
        [nu]\tNovo Usuário
        [q]\tSair
    """
    return input(textwrap.dedent(menu).strip() + "\n=> ")

def filtrar_usuario(cpf, usuarios):
    return next((u for u in usuarios if u["cpf"] == cpf), None)

def filtrar_contas_por_cpf(cpf, contas):
    return [c for c in contas if c["usuario_cpf"] == cpf]

def obter_conta(cpf, numero_conta, contas):
    return next((c for c in contas if c["usuario_cpf"] == cpf and c["numero_conta"] == numero_conta), None)


def depositar(conta, valor):
    if valor > 0:
        conta["saldo"] += valor
        conta["extrato"] += f"Depósito:\tR$ {valor:.2f}\n"
        print("\n*** Depósito realizado com sucesso! ***")
    else:
        print("\n*** Operação falhou! Valor inválido! ***")

def pode_sacar(conta, valor, limite, limite_saques):
    if valor > conta["saldo"]:
        print("\n*** Operação falhou! Saldo insuficiente! ***")
        return False
    if valor > limite:
        print("\n*** Operação falhou! Valor excede o limite de saque! ***")
        return False
    if conta["numero_saques"] >= limite_saques:
        print("\n*** Operação falhou! Número máximo de saques excedido! ***")
        return False
    if valor <= 0:
        print("\n*** Operação falhou! Valor inválido! ***")
        return False
    return True

def sacar(conta, valor, limite, limite_saques):
    if not pode_sacar(conta, valor, limite, limite_saques):
        return
    conta["saldo"] -= valor
    conta["numero_saques"] += 1
    conta["extrato"] += f"Saque:\t\tR$ {valor:.2f}\n"
    print("\n*** Saque realizado com sucesso! ***")

def exibir_extrato(conta):
    print("\n******************** EXTRATO ********************")
    print("Não foram realizadas movimentações!" if not conta["extrato"] else conta["extrato"], end="")
    print(f"\nSaldo:\t\tR$ {conta['saldo']:.2f}")
    print("**************************************************")

def criar_usuario(usuarios):
    cpf_input = input("Informe o CPF (somente números ou com máscara): ").strip()
    if not is_cpf_valido(cpf_input):
        print("\n*** CPF inválido! Digite um CPF válido. ***\n")
        return
    cpf = limpar_cpf(cpf_input)

    if filtrar_usuario(cpf, usuarios):
        print("\n*** Já existe usuário com esse CPF! ***\n")
        return

    nome = input("Informe o nome completo: ").strip()
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ").strip()
    endereco = input("Informe o endereço (logradouro, nº - Bairro - Cidade/UF): ").strip()

    usuarios.append({
        "nome": nome,
        "data_nascimento": data_nascimento,
        "cpf": cpf,
        "endereco": endereco
    })
    print("\n*** Usuário criado com sucesso! ***")

def criar_conta(agencia, proximo_numero_conta, usuarios, contas):
    cpf_input = input("Informe o CPF do usuário: ").strip()
    if not is_cpf_valido(cpf_input):
        print("\n*** CPF inválido! ***")
        return None
    cpf = limpar_cpf(cpf_input)

    usuario = filtrar_usuario(cpf, usuarios)
    if not usuario:
        print("\n*** Usuário não encontrado. Crie o usuário antes de abrir conta. ***")
        return None

    conta = {
        "agencia": agencia,
        "numero_conta": proximo_numero_conta,
        "usuario_cpf": cpf,
        "saldo": 0.0,
        "extrato": "",
        "numero_saques": 0,
    }
    contas.append(conta)
    print("\n*** Conta criada e vinculada ao CPF informado! ***")
    return conta

def listar_contas_por_cpf(usuarios, contas):
    cpf_input = input("Informe o CPF: ").strip()
    if not is_cpf_valido(cpf_input):
        print("\n*** CPF inválido! ***")
        return
    cpf = limpar_cpf(cpf_input)

    usuario = filtrar_usuario(cpf, usuarios)
    if not usuario:
        print("\n*** Usuário não encontrado. ***")
        return

    contas_do_usuario = filtrar_contas_por_cpf(cpf, contas)
    if not contas_do_usuario:
        print("\n*** Usuário não possui contas. ***")
        return

    print(f"\nContas de {usuario['nome']} (CPF {cpf}):")
    for conta in contas_do_usuario:
        linha = f"""\
            Agência:\t{conta['agencia']}
            C/C:\t\t{conta['numero_conta']}
            Saldo:\t\tR$ {conta['saldo']:.2f}
        """
        print("-" * 50)
        print(textwrap.dedent(linha).strip())

def selecionar_conta(usuarios, contas):
    cpf_input = input("Informe o CPF: ").strip()
    if not is_cpf_valido(cpf_input):
        print("\n*** CPF inválido! ***")
        return None
    cpf = limpar_cpf(cpf_input)

    usuario = filtrar_usuario(cpf, usuarios)
    if not usuario:
        print("\n*** Usuário não encontrado. ***")
        return None

    contas_do_usuario = filtrar_contas_por_cpf(cpf, contas)
    if not contas_do_usuario:
        print("\n*** Usuário não possui contas. ***")
        return None

    print("\nContas disponíveis:")
    for c in contas_do_usuario:
        print(f"- Agência {c['agencia']} C/C {c['numero_conta']} (Saldo R$ {c['saldo']:.2f})")

    try:
        numero_conta = int(input("Informe o número da conta: ").strip())
    except ValueError:
        print("\n*** Número de conta inválido. ***")
        return None

    conta = obter_conta(cpf, numero_conta, contas)
    if not conta:
        print("\n*** Conta não encontrada para este CPF. ***")
        return None
    return conta

def main():
    LIMITE_SAQUES = 3
    AGENCIA = "0001"
    LIMITE_SAQUE_VALOR = 500.0

    usuarios = []
    contas = []
    proximo_numero_conta = 1

    while True:
        opcao = menu().strip().lower()

        if opcao == "nu":
            criar_usuario(usuarios)

        elif opcao == "nc":
            conta = criar_conta(AGENCIA, proximo_numero_conta, usuarios, contas)
            if conta:
                proximo_numero_conta += 1

        elif opcao == "lc":
            listar_contas_por_cpf(usuarios, contas)

        elif opcao == "d":
            conta = selecionar_conta(usuarios, contas)
            if conta:
                try:
                    valor = float(input("Informe o valor de depósito: ").replace(",", "."))
                except ValueError:
                    print("\n*** Valor inválido. ***")
                else:
                    depositar(conta, valor)

        elif opcao == "s":
            conta = selecionar_conta(usuarios, contas)
            if conta:
                try:
                    valor = float(input("Informe o valor de saque: ").replace(",", "."))
                except ValueError:
                    print("\n*** Valor inválido. ***")
                else:
                    sacar(conta, valor, LIMITE_SAQUE_VALOR, LIMITE_SAQUES)

        elif opcao == "e":
            conta = selecionar_conta(usuarios, contas)
            if conta:
                exibir_extrato(conta)

        elif opcao == "q":
            break

        else:
            print("Operação inválida, selecione novamente a opção desejada!")

if __name__ == "__main__":
    main()