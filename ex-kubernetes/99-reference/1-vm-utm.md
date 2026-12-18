# VM 준비 (UTM)

Mac에서 Ubuntu VM 3대(마스터 1, 워커 2)로 클러스터를 만들 때의 네트워크 구성.

- 공유 네트워크(NAT): VM끼리, 그리고 VM에서 인터넷으로 통신. Wi-Fi가 바뀌어도 VM의 IP가 유지된다
- 에뮬레이트 VLAN: Mac에서 SSH로 접속. VM마다 포트포워딩 설정 (22 → 2220, 2221, 2222)

```bash
# VM 안에서: SSH 서버 설치
sudo apt update && sudo apt install -y openssh-server
sudo systemctl enable --now ssh
sudo systemctl status ssh

sudo nano /etc/netplan/50-cloud-init.yaml    # SSH용 인터페이스에 dhcp4: true
sudo netplan apply

# Mac에서: 포트로 VM을 구분해 접속
ssh -p 2220 <계정>@127.0.0.1                  # 마스터
ssh -p 2221 <계정>@127.0.0.1                  # 워커 1
```
