# 大模型基础 · 概念范围

自回归语言模型用已有 token 预测下一个 token。输入位置 i 的状态只能使用允许访问的上下文，Next-Token Prediction 用该位置的输出预测位置 i+1 的 token。注意力控制信息流，损失函数指定哪些预测参与参数更新。

Self-Attention 从同一组隐藏状态构造 Query、Key 和 Value。Cross-Attention 的 Query 来自目标序列，Key 和 Value 来自编码后的源序列。编码器、因果解码器与编码器解码器模型据此形成不同的数据流。
